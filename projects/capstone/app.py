"""Capstone reference implementation (runnable subset).

Run with:  uvicorn projects.capstone.app:app --reload
Docs at:   http://127.0.0.1:8000/docs

Scope: authentication, sections, enrolment with capacity and duplicate rules, grade
recording with an audit trail, transcript with GPA. It deliberately omits the outbox,
prerequisites and pagination listed in README.md section 7.
"""

from __future__ import annotations

import hashlib
import os
import secrets
import sqlite3
import threading
import time
from collections.abc import Iterator
from contextlib import contextmanager
from decimal import ROUND_HALF_UP, Decimal

import jwt
from fastapi import Depends, FastAPI, Header, HTTPException, Request
from fastapi.responses import JSONResponse
from pydantic import BaseModel, ConfigDict, Field

SECRET = os.environ.get("CAPSTONE_SECRET") or secrets.token_hex(32)
TTL = 3600
MAX_ACTIVE = 6
GRADE_POINTS = {"A": "4.0", "B": "3.0", "C": "2.0", "D": "1.0", "F": "0.0"}


class DomainError(Exception):
    pass


class NotFound(DomainError):
    pass


class Conflict(DomainError):
    pass


class PermissionDenied(DomainError):
    pass


def connect() -> sqlite3.Connection:
    conn = sqlite3.connect(":memory:", check_same_thread=False)
    conn.row_factory = sqlite3.Row
    # SQLite ignores foreign keys unless they are switched on for the connection.
    # Without this the REFERENCES clauses below are documentation, not constraints.
    conn.execute("PRAGMA foreign_keys = ON")
    conn.executescript(
        """
        CREATE TABLE account (
            email    TEXT PRIMARY KEY,
            pw_hash  TEXT NOT NULL,
            subject  TEXT NOT NULL UNIQUE,
            role     TEXT NOT NULL CHECK (role IN ('student', 'faculty'))
        );
        CREATE TABLE section (
            section_id TEXT PRIMARY KEY,
            course     TEXT NOT NULL,
            title      TEXT NOT NULL,
            credits    INTEGER NOT NULL CHECK (credits > 0),
            capacity   INTEGER NOT NULL CHECK (capacity > 0),
            instructor TEXT NOT NULL
        );
        CREATE TABLE enrolment (
            enrolment_id TEXT PRIMARY KEY,
            student_id   TEXT NOT NULL REFERENCES account(subject),
            section_id   TEXT NOT NULL REFERENCES section(section_id),
            status       TEXT NOT NULL CHECK (status IN ('active', 'dropped')),
            created_at   TEXT NOT NULL
        );
        CREATE UNIQUE INDEX one_active_enrolment
            ON enrolment (student_id, section_id) WHERE status = 'active';
        CREATE TABLE grade (
            enrolment_id TEXT PRIMARY KEY REFERENCES enrolment(enrolment_id),
            letter       TEXT NOT NULL CHECK (letter IN ('A', 'B', 'C', 'D', 'F')),
            recorded_by  TEXT NOT NULL,
            recorded_at  TEXT NOT NULL
        );
        CREATE TABLE grade_audit (
            audit_id     INTEGER PRIMARY KEY AUTOINCREMENT,
            enrolment_id TEXT NOT NULL REFERENCES enrolment(enrolment_id),
            old_letter   TEXT,
            new_letter   TEXT NOT NULL,
            actor        TEXT NOT NULL,
            at           TEXT NOT NULL
        );
        """
    )
    return conn


def now() -> str:
    return time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())


def hash_pw(password: str) -> str:
    salt = secrets.token_bytes(16)
    digest = hashlib.scrypt(password.encode(), salt=salt, n=2 ** 14, r=8, p=1, dklen=32)
    return f"scrypt${salt.hex()}${digest.hex()}"


def verify_pw(password: str, stored: str) -> bool:
    _, salt_hex, digest_hex = stored.split("$")
    digest = hashlib.scrypt(password.encode(), salt=bytes.fromhex(salt_hex),
                            n=2 ** 14, r=8, p=1, dklen=32)
    return secrets.compare_digest(digest.hex(), digest_hex)


# A sqlite3 connection may not be used by two threads at once, even with
# check_same_thread=False, and FastAPI runs sync endpoints in a thread pool. Every
# statement therefore goes through one re-entrant lock. This lock is a workaround for a
# driver limitation, not the mechanism that prevents overselling: that is the conditional
# INSERT ... SELECT in `enrol` (ADR-002).
#
# The lock has to cover a read as a whole, not only the call that starts it. A sqlite3
# cursor is stepped lazily, so returning one and fetching afterwards reads the shared
# connection with no lock held, and another thread's COMMIT/ROLLBACK can then end the
# pending statement. That is what made `enrol` answer 404 for a section that existed; see
# reports/CI_CONCURRENCY_50_RUN_ANALYSIS.md. `execute` therefore reads its rows before the
# lock is released and hands back a `_Result`, never a live cursor.
DB_LOCK = threading.RLock()


class _Result:
    """Rows already read from the connection, so no live cursor escapes the lock.

    Callers keep the cursor-style interface they used before (`fetchone`, `fetchall`,
    iteration, `rowcount`), but the rows are a list fixed at the moment the statement ran,
    so a later COMMIT or ROLLBACK in another thread cannot change what this reports.
    """

    __slots__ = ("_rows", "rowcount")

    def __init__(self, rows: list[sqlite3.Row], rowcount: int) -> None:
        self._rows = rows
        self.rowcount = rowcount

    def fetchone(self) -> sqlite3.Row | None:
        return self._rows[0] if self._rows else None

    def fetchall(self) -> list[sqlite3.Row]:
        return list(self._rows)

    def __iter__(self) -> Iterator[sqlite3.Row]:
        return iter(self._rows)

    def __len__(self) -> int:
        return len(self._rows)


class _LockedConnection:
    """Serialises access to the single in-memory connection."""

    def __init__(self, conn: sqlite3.Connection) -> None:
        self._conn = conn

    @property
    def in_transaction(self) -> bool:
        """True while a unit of work is open on the shared connection."""
        with DB_LOCK:
            return self._conn.in_transaction

    def execute(self, sql: str, params: tuple = ()) -> _Result:
        with DB_LOCK:
            cursor = self._conn.execute(sql, params)
            # fetchall() steps the statement to completion first, so rowcount is final for
            # queries and for conditional DML (INSERT ... SELECT ... WHERE).
            return _Result(cursor.fetchall(), cursor.rowcount)

    def executescript(self, script: str) -> _Result:
        with DB_LOCK:
            cursor = self._conn.executescript(script)
            return _Result([], cursor.rowcount)

    def commit(self) -> None:
        with DB_LOCK:
            self._conn.commit()

    def rollback(self) -> None:
        with DB_LOCK:
            self._conn.rollback()


@contextmanager
def _unit_of_work() -> Iterator[None]:
    """Run one logical operation as a single critical section.

    Statements, commit and rollback happen under one acquisition of `DB_LOCK`, so no other
    request can interleave a statement between this operation's write and its commit.
    `DB_LOCK` is re-entrant, so the `DB.execute`/`commit`/`rollback` calls inside the block
    re-enter it on the same thread instead of deadlocking. Any exception - including one
    this operation raises on purpose - rolls back, so an unfinished transaction can never
    leak into the next request and be committed or discarded by it.
    """
    with DB_LOCK:
        try:
            yield
        except BaseException:
            DB.rollback()
            raise
        DB.commit()


DB = _LockedConnection(connect())
# Seeded demo faculty account. In production, faculty roles come from the institution's
# identity provider; the password here is a development fixture, overridable by env.
DEMO_FACULTY_EMAIL = "faculty@example.edu"
DEMO_FACULTY_PASSWORD = os.environ.get("CAPSTONE_FACULTY_PASSWORD", "capstone-demo-password")

DB.executescript(
    """
    INSERT INTO section VALUES ('CS201-A', 'CS201', 'Data Structures', 3, 2, 'F-1');
    INSERT INTO section VALUES ('CS202-A', 'CS202', 'Databases', 3, 40, 'F-2');
    """
)
DB.execute("INSERT INTO account VALUES (?,?,?,?)",
           (DEMO_FACULTY_EMAIL, hash_pw(DEMO_FACULTY_PASSWORD), "F-1", "faculty"))
DB.commit()


def make_token(subject: str, role: str) -> str:
    issued = int(time.time())
    return jwt.encode({"sub": subject, "role": role, "iat": issued, "exp": issued + TTL},
                      SECRET, algorithm="HS256")


def current(who: dict) -> dict:
    return who


def current_user(authorization: str = Header(default="")) -> dict:
    if not authorization.startswith("Bearer "):
        raise HTTPException(status_code=401, detail="missing bearer token",
                            headers={"WWW-Authenticate": "Bearer"})
    try:
        return jwt.decode(authorization.removeprefix("Bearer "), SECRET, algorithms=["HS256"])
    except jwt.PyJWTError as exc:
        raise HTTPException(status_code=401, detail=f"invalid token: {exc}",
                            headers={"WWW-Authenticate": "Bearer"})


class RegisterIn(BaseModel):
    """Public self-registration creates *students only*.

    `role` is deliberately absent: accepting it would let any caller register as
    faculty and grade students (mass assignment / privilege escalation). Faculty
    accounts are provisioned out of band -- see the seeded account below.
    """

    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)

    email: str = Field(pattern=r"^[^@\s]+@[^@\s]+\.[a-z]+$", max_length=120)
    password: str = Field(min_length=12, max_length=128)


class LoginIn(BaseModel):
    model_config = ConfigDict(extra="forbid")

    email: str
    password: str


class EnrolIn(BaseModel):
    model_config = ConfigDict(extra="forbid")

    section_id: str


class GradeIn(BaseModel):
    model_config = ConfigDict(extra="forbid")

    letter: str = Field(pattern=r"^[ABCDF]$")


def active_count(section_id: str) -> int:
    return DB.execute("SELECT COUNT(*) FROM enrolment WHERE section_id = ? AND status='active'",
                      (section_id,)).fetchone()[0]


def active_for_student(student_id: str) -> int:
    return DB.execute("SELECT COUNT(*) FROM enrolment WHERE student_id = ? AND status='active'",
                      (student_id,)).fetchone()[0]


def gpa(rows: list[tuple[int, str]]) -> str:
    if not rows:
        return "0.00"
    credits = sum(Decimal(c) for c, _ in rows)
    points = sum(Decimal(c) * Decimal(GRADE_POINTS[l]) for c, l in rows)
    return str((points / credits).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP))


app = FastAPI(title="Capstone — University Platform", version="1.0.0")

STATUS = {NotFound: 404, Conflict: 409, PermissionDenied: 403}


@app.exception_handler(DomainError)
def on_domain_error(request: Request, exc: DomainError) -> JSONResponse:
    code = STATUS.get(type(exc), 400)
    return JSONResponse(status_code=code, content={
        "type": f"https://api.example.edu/problems/{type(exc).__name__.lower()}",
        "title": type(exc).__name__, "status": code, "detail": str(exc),
        "instance": request.url.path})


@app.get("/healthz", include_in_schema=False)
def healthz() -> dict:
    return {"status": "ok"}


@app.post("/api/v1/auth/register", status_code=201)
def register(payload: RegisterIn) -> dict:
    subject = "S-" + secrets.token_hex(4)
    # Hashing is pure CPU and touches no shared state; keep it out of the critical section.
    pw_hash = hash_pw(payload.password)
    with _unit_of_work():
        try:
            DB.execute("INSERT INTO account VALUES (?,?,?,?)",
                       (payload.email.lower(), pw_hash, subject, "student"))
        except sqlite3.IntegrityError as exc:
            raise Conflict("email is already registered") from exc
    return {"subject": subject, "role": "student"}


@app.post("/api/v1/auth/login")
def login(payload: LoginIn) -> dict:
    row = DB.execute("SELECT * FROM account WHERE email = ?", (payload.email.lower(),)).fetchone()
    if row is None or not verify_pw(payload.password, row["pw_hash"]):
        raise HTTPException(status_code=401, detail="invalid email or password")
    return {"access_token": make_token(row["subject"], row["role"]), "token_type": "bearer"}


@app.get("/api/v1/sections")
def sections() -> list[dict]:
    # One critical section so `enrolled` and `seats_left` describe the same instant.
    with DB_LOCK:
        return [{**dict(row), "enrolled": active_count(row["section_id"]),
                 "seats_left": row["capacity"] - active_count(row["section_id"])}
                for row in DB.execute("SELECT * FROM section ORDER BY section_id")]


@app.post("/api/v1/sections/{section_id}/enrolments", status_code=201)
def enrol(section_id: str, who: dict = Depends(current_user)) -> dict:
    if who["role"] != "student":
        raise PermissionDenied("only students may enrol themselves")
    # The lookup and the write are one critical section: a section that exists must never
    # be reported missing because another thread committed between the two calls.
    with DB_LOCK:
        section = DB.execute("SELECT * FROM section WHERE section_id = ?",
                             (section_id,)).fetchone()
        if section is None:
            raise NotFound(f"section {section_id} not found")
        # One statement decides and writes, so the capacity and enrolment-limit checks
        # cannot be interleaved with a concurrent insert (ADR-002, corrected in Phase 7).
        # A separate SELECT-then-INSERT lets two requests both read a spare seat.
        return _insert_enrolment(section_id, who, secrets.token_hex(6))


def _insert_enrolment(section_id: str, who: dict, enrolment_id: str) -> dict:
    with _unit_of_work():
        try:
            inserted = DB.execute(
                "INSERT INTO enrolment (enrolment_id, student_id, section_id, status, created_at)"
                " SELECT ?, ?, ?, 'active', ?"
                " WHERE (SELECT COUNT(*) FROM enrolment"
                "        WHERE section_id = ? AND status = 'active')"
                "       < (SELECT capacity FROM section WHERE section_id = ?)"
                "   AND (SELECT COUNT(*) FROM enrolment"
                "        WHERE student_id = ? AND status = 'active')"
                "       < ?",
                (enrolment_id, who["sub"], section_id, now(),
                 section_id, section_id, who["sub"], MAX_ACTIVE),
            )
        except sqlite3.IntegrityError as exc:
            raise Conflict("already enrolled in this section") from exc

        if inserted.rowcount == 0:
            if active_for_student(who["sub"]) >= MAX_ACTIVE:
                raise Conflict(f"at most {MAX_ACTIVE} active enrolments")
            raise Conflict("section is full")
        return {"enrolment_id": enrolment_id}


@app.delete("/api/v1/enrolments/{enrolment_id}", status_code=204)
def drop(enrolment_id: str, who: dict = Depends(current_user)):
    with _unit_of_work():
        row = DB.execute("SELECT student_id FROM enrolment WHERE enrolment_id = ?",
                         (enrolment_id,)).fetchone()
        if row is None:
            raise NotFound(f"enrolment {enrolment_id} not found")
        if who["role"] == "student" and row["student_id"] != who["sub"]:
            raise PermissionDenied("students may only drop their own enrolments")
        DB.execute("UPDATE enrolment SET status='dropped' WHERE enrolment_id = ?",
                   (enrolment_id,))
    return None


@app.post("/api/v1/enrolments/{enrolment_id}/grade")
def grade(enrolment_id: str, payload: GradeIn, who: dict = Depends(current_user)) -> dict:
    if who["role"] != "faculty":
        raise PermissionDenied("only faculty may record grades")
    with _unit_of_work():
        row = DB.execute("SELECT student_id, status FROM enrolment WHERE enrolment_id = ?",
                         (enrolment_id,)).fetchone()
        if row is None:
            raise NotFound(f"enrolment {enrolment_id} not found")
        if row["status"] != "active":
            # A withdrawn enrolment is history: it can be read, not graded.
            raise Conflict("enrolment is not active; grade a live enrolment")
        old = DB.execute("SELECT letter FROM grade WHERE enrolment_id = ?",
                         (enrolment_id,)).fetchone()
        DB.execute(
            "INSERT INTO grade VALUES (?,?,?,?) ON CONFLICT (enrolment_id) DO UPDATE SET"
            " letter = excluded.letter, recorded_by = excluded.recorded_by,"
            " recorded_at = excluded.recorded_at",
            (enrolment_id, payload.letter, who["sub"], now()))
        DB.execute("INSERT INTO grade_audit (enrolment_id, old_letter, new_letter, actor, at)"
                   " VALUES (?,?,?,?,?)",
                   (enrolment_id, old["letter"] if old else None, payload.letter, who["sub"],
                    now()))
    return {"enrolment_id": enrolment_id, "letter": payload.letter}


@app.get("/api/v1/students/me/transcript")
def transcript(who: dict = Depends(current_user)) -> dict:
    # Every graded enrolment counts, including one dropped afterwards: completed
    # coursework must not vanish from a transcript because the row is soft-deleted.
    # Ungraded dropped rows still do not appear, because the join to `grade` excludes them.
    rows = DB.execute(
        "SELECT s.course, s.credits, g.letter FROM enrolment e"
        " JOIN section s ON s.section_id = e.section_id"
        " JOIN grade g ON g.enrolment_id = e.enrolment_id"
        " WHERE e.student_id = ? ORDER BY s.course",
        (who["sub"],)).fetchall()
    records = [(row["credits"], row["letter"]) for row in rows]
    return {"courses": [dict(r) for r in rows], "gpa": gpa(records)}


@app.get("/api/v1/audit/{enrolment_id}")
def audit(enrolment_id: str, who: dict = Depends(current_user)) -> list[dict]:
    if who["role"] != "faculty":
        raise PermissionDenied("audit is available to faculty")
    rows = DB.execute("SELECT * FROM grade_audit WHERE enrolment_id = ? ORDER BY audit_id",
                      (enrolment_id,)).fetchall()
    return [dict(r) for r in rows]
