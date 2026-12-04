"""A complete, small, secured student API (Module 08).

Run with:  uvicorn examples.fastapi.student_api.main:app --reload
Docs at:   http://127.0.0.1:8000/docs

Storage is SQLite in memory, so the example runs with no setup. In a real service this
would be a pooled connection per request and a real database; the layering below is what
matters, and it is identical.
"""

from __future__ import annotations

import hashlib
import os
import secrets
import sqlite3
import time

import jwt
from fastapi import Depends, FastAPI, Header, HTTPException, Request, status
from fastapi.responses import JSONResponse
from pydantic import BaseModel, ConfigDict, Field

SECRET = os.environ.get("SE_API_SECRET") or secrets.token_hex(32)
TOKEN_TTL = 3600


class Conflict(Exception):
    pass


class NotFound(Exception):
    pass


def connect() -> sqlite3.Connection:
    conn = sqlite3.connect(":memory:", check_same_thread=False)
    conn.row_factory = sqlite3.Row
    conn.executescript(
        """
        CREATE TABLE student (
            student_id TEXT PRIMARY KEY,
            email      TEXT NOT NULL UNIQUE,
            full_name  TEXT NOT NULL,
            password   TEXT NOT NULL
        );
        CREATE TABLE course (
            code     TEXT PRIMARY KEY,
            title    TEXT NOT NULL,
            credits  INTEGER NOT NULL
        );
        CREATE TABLE enrolment (
            id         INTEGER PRIMARY KEY AUTOINCREMENT,
            student_id TEXT NOT NULL REFERENCES student(student_id),
            code       TEXT NOT NULL REFERENCES course(code),
            UNIQUE (student_id, code)
        );
        """
    )
    return conn


DB = connect()
DB.executescript(
    """
    INSERT INTO course VALUES ('CS201', 'Data Structures', 3);
    INSERT INTO course VALUES ('CS202', 'Databases', 3);
    """
)


def hash_password(password: str) -> str:
    salt = secrets.token_bytes(16)
    digest = hashlib.scrypt(password.encode(), salt=salt, n=2 ** 14, r=8, p=1, dklen=32)
    return f"scrypt${salt.hex()}${digest.hex()}"


def verify_password(password: str, stored: str) -> bool:
    _, salt_hex, digest_hex = stored.split("$")
    digest = hashlib.scrypt(password.encode(), salt=bytes.fromhex(salt_hex),
                            n=2 ** 14, r=8, p=1, dklen=32)
    return secrets.compare_digest(digest.hex(), digest_hex)


def issue_token(student_id: str) -> str:
    now = int(time.time())
    return jwt.encode({"sub": student_id, "iat": now, "exp": now + TOKEN_TTL},
                      SECRET, algorithm="HS256")


def current_student(authorization: str = Header(default="")) -> str:
    if not authorization.startswith("Bearer "):
        raise HTTPException(status_code=401, detail="missing bearer token",
                            headers={"WWW-Authenticate": "Bearer"})
    try:
        claims = jwt.decode(authorization.removeprefix("Bearer "), SECRET,
                            algorithms=["HS256"])
    except jwt.PyJWTError as exc:
        raise HTTPException(status_code=401, detail=f"invalid token: {exc}",
                            headers={"WWW-Authenticate": "Bearer"})
    return str(claims["sub"])


class RegisterIn(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)

    email: str = Field(min_length=5, max_length=120, pattern=r"^[^@\s]+@[^@\s]+\.[a-z]+$")
    full_name: str = Field(min_length=2, max_length=80)
    password: str = Field(min_length=12, max_length=128)


class LoginIn(BaseModel):
    model_config = ConfigDict(extra="forbid")

    email: str
    password: str


class TokenOut(BaseModel):
    access_token: str
    token_type: str = "bearer"


class EnrolIn(BaseModel):
    model_config = ConfigDict(extra="forbid")

    code: str


app = FastAPI(title="Student API", version="1.0.0")


@app.exception_handler(Conflict)
def on_conflict(request: Request, exc: Conflict) -> JSONResponse:
    return JSONResponse(status_code=409, content={
        "type": "https://api.example.edu/problems/conflict", "title": "Conflict",
        "status": 409, "detail": str(exc), "instance": request.url.path})


@app.exception_handler(NotFound)
def on_not_found(request: Request, exc: NotFound) -> JSONResponse:
    return JSONResponse(status_code=404, content={
        "type": "https://api.example.edu/problems/not-found", "title": "Not Found",
        "status": 404, "detail": str(exc), "instance": request.url.path})


@app.get("/healthz", include_in_schema=False)
def healthz() -> dict:
    return {"status": "ok"}


@app.post("/api/v1/auth/register", status_code=status.HTTP_201_CREATED)
def register(payload: RegisterIn) -> dict:
    student_id = secrets.token_hex(6)
    try:
        DB.execute(
            "INSERT INTO student (student_id, email, full_name, password) VALUES (?,?,?,?)",
            (student_id, payload.email.lower(), payload.full_name,
             hash_password(payload.password)),
        )
    except sqlite3.IntegrityError as exc:
        raise Conflict("email is already registered") from exc
    DB.commit()
    return {"student_id": student_id, "email": payload.email.lower()}


@app.post("/api/v1/auth/login", response_model=TokenOut)
def login(payload: LoginIn) -> dict:
    row = DB.execute("SELECT student_id, password FROM student WHERE email = ?",
                     (payload.email.lower(),)).fetchone()
    if row is None or not verify_password(payload.password, row["password"]):
        raise HTTPException(status_code=401, detail="invalid email or password")
    return {"access_token": issue_token(row["student_id"])}


@app.get("/api/v1/courses")
def courses() -> list[dict]:
    return [dict(row) for row in DB.execute("SELECT * FROM course ORDER BY code")]


@app.post("/api/v1/enrolments", status_code=201)
def enrol(payload: EnrolIn, student_id: str = Depends(current_student)) -> dict:
    if DB.execute("SELECT 1 FROM course WHERE code = ?", (payload.code,)).fetchone() is None:
        raise NotFound(f"course {payload.code} not found")
    try:
        cur = DB.execute("INSERT INTO enrolment (student_id, code) VALUES (?, ?)",
                         (student_id, payload.code))
    except sqlite3.IntegrityError as exc:
        raise Conflict("already enrolled in this course") from exc
    DB.commit()
    return {"enrolment_id": cur.lastrowid, "code": payload.code}


@app.get("/api/v1/students/me/enrolments")
def my_enrolments(student_id: str = Depends(current_student)) -> dict:
    rows = DB.execute(
        "SELECT e.id, c.code, c.title, c.credits FROM enrolment e"
        " JOIN course c ON c.code = e.code WHERE e.student_id = ? ORDER BY c.code",
        (student_id,)).fetchall()
    return {"student_id": student_id, "enrolments": [dict(r) for r in rows]}
