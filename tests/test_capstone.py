"""Capstone reference implementation: security, capacity and transcript rules.

These tests were added during the Phase 7 audit after independent probes found three
defects in `projects/capstone/app.py`:

1. capacity could be exceeded by concurrent enrolments (check and insert were separate
   statements);
2. a graded course disappeared from the transcript once the enrolment was dropped;
3. a withdrawn enrolment could still be graded.

Each test below fails against the pre-audit implementation and passes against the fix,
so the behaviour cannot silently regress.
"""

from __future__ import annotations

import secrets
import sqlite3
import threading

import jwt
import pytest
from fastapi.testclient import TestClient

from projects.capstone import app as cap

client = TestClient(cap.app)
FACULTY = {"Authorization": f"Bearer {cap.make_token('F-1', 'faculty')}"}
# HMAC test key: deterministic, local, test-only, 41 bytes. A shorter key makes PyJWT
# emit InsecureKeyLengthWarning while still proving the same thing - a wrong key is
# rejected - so the length is raised instead of the assertion being relaxed.
FORGED_KEY = "forged-test-key-that-is-not-the-signing-key"


def new_student(api: TestClient | None = None) -> tuple[str, dict[str, str]]:
    """Register a fresh student and return (subject, auth header).

    A caller that runs in several threads must pass its own client: `TestClient` wraps
    one httpx transport and is not thread-safe, so sharing it would test the harness
    rather than the application.
    """
    api = api or client
    email = f"audit-{secrets.token_hex(6)}@example.edu"
    response = api.post("/api/v1/auth/register", json={"email": email, "password": "a" * 14})
    assert response.status_code == 201, response.text
    subject = response.json()["subject"]
    return subject, {"Authorization": f"Bearer {cap.make_token(subject, 'student')}"}


def enrol(headers: dict[str, str], section: str = "CS202-A") -> str:
    response = client.post(f"/api/v1/sections/{section}/enrolments", headers=headers)
    assert response.status_code == 201, response.text
    return response.json()["enrolment_id"]


# --------------------------------------------------------------------- GPA maths
@pytest.mark.parametrize(
    "records, expected",
    [
        ([(3, "A")], "4.00"),
        ([(3, "A"), (3, "B")], "3.50"),
        ([(4, "A"), (1, "F")], "3.20"),          # credit weighted, not a mean of grades
        ([(3, "B"), (3, "C"), (4, "A")], "3.10"),
        ([(1, "A"), (2, "B")], "3.33"),          # 10/3 rounded half-up
        ([(3, "D"), (3, "F")], "0.50"),
        ([], "0.00"),                            # empty transcript is 0.00, not an error
    ],
)
def test_gpa_is_credit_weighted(records, expected):
    assert cap.gpa(records) == expected


# ------------------------------------------------------------------- capacity race
def test_concurrent_enrolment_cannot_exceed_capacity():
    """Capacity 2, eight concurrent requests: exactly two may succeed."""
    cap.DB.execute("DELETE FROM enrolment WHERE section_id = 'RACE-A'")
    cap.DB.execute(
        "INSERT OR REPLACE INTO section VALUES ('RACE-A', 'RACE101', 'Race', 3, 2, 'F-1')")
    cap.DB.commit()

    statuses: list[int] = []
    lock = threading.Lock()

    def attempt() -> None:
        api = TestClient(cap.app)          # one client per thread, see new_student()
        _, headers = new_student(api)
        response = api.post("/api/v1/sections/RACE-A/enrolments", headers=headers)
        with lock:
            statuses.append(response.status_code)

    threads = [threading.Thread(target=attempt) for _ in range(8)]
    for thread in threads:
        thread.start()
    for thread in threads:
        thread.join()

    assert statuses.count(201) == 2, statuses
    assert all(code in (201, 409) for code in statuses), statuses
    assert cap.active_count("RACE-A") == 2


# --------------------------------------------------------------- transcript history
def test_graded_course_survives_a_drop():
    _, headers = new_student()
    enrolment_id = enrol(headers)
    assert client.post(f"/api/v1/enrolments/{enrolment_id}/grade",
                       json={"letter": "B"}, headers=FACULTY).status_code == 200

    before = client.get("/api/v1/students/me/transcript", headers=headers).json()
    assert client.delete(f"/api/v1/enrolments/{enrolment_id}", headers=headers).status_code == 204
    after = client.get("/api/v1/students/me/transcript", headers=headers).json()

    assert after == before
    assert after["gpa"] == "3.00"


def test_ungraded_dropped_enrolment_is_not_on_the_transcript():
    _, headers = new_student()
    enrolment_id = enrol(headers)
    assert client.delete(f"/api/v1/enrolments/{enrolment_id}", headers=headers).status_code == 204
    assert client.get("/api/v1/students/me/transcript", headers=headers).json() == {
        "courses": [], "gpa": "0.00"}


def test_withdrawn_enrolment_cannot_be_graded():
    _, headers = new_student()
    enrolment_id = enrol(headers)
    assert client.delete(f"/api/v1/enrolments/{enrolment_id}", headers=headers).status_code == 204
    response = client.post(f"/api/v1/enrolments/{enrolment_id}/grade",
                           json={"letter": "A"}, headers=FACULTY)
    assert response.status_code == 409


# --------------------------------------------------------------------- authorisation
def test_grade_requires_faculty_role():
    _, headers = new_student()
    enrolment_id = enrol(headers)
    assert client.post(f"/api/v1/enrolments/{enrolment_id}/grade",
                       json={"letter": "A"}, headers=headers).status_code == 403


def test_registration_cannot_assign_a_role():
    response = client.post("/api/v1/auth/register",
                           json={"email": f"esc-{secrets.token_hex(4)}@example.edu",
                                 "password": "a" * 14, "role": "faculty"})
    assert response.status_code == 422


def test_faculty_cannot_enrol_as_a_student():
    assert client.post("/api/v1/sections/CS202-A/enrolments", headers=FACULTY).status_code == 403


# ------------------------------------------------------------------------- tokens
def test_expired_and_forged_tokens_are_rejected():
    expired = jwt.encode({"sub": "S-x", "role": "faculty", "exp": 1_000_000_000},
                         cap.SECRET, algorithm="HS256")
    forged = jwt.encode({"sub": "S-x", "role": "faculty", "exp": 2_000_000_000},
                        FORGED_KEY, algorithm="HS256")
    unsigned = jwt.encode({"sub": "S-x", "role": "faculty", "exp": 2_000_000_000},
                          key="", algorithm="none")

    for token in (expired, forged, unsigned):
        response = client.get("/api/v1/students/me/transcript",
                              headers={"Authorization": f"Bearer {token}"})
        assert response.status_code == 401
    assert client.get("/api/v1/students/me/transcript").status_code == 401


def test_passwords_are_salted_and_never_stored_in_plaintext():
    password = "a" * 14
    first, second = cap.hash_pw(password), cap.hash_pw(password)
    assert first.startswith("scrypt$")
    assert password not in first
    assert first != second, "each hash must use a fresh salt"
    assert cap.verify_pw(password, first) and not cap.verify_pw("wrong", first)


# ---------------------------------------------------------------- schema integrity
def test_foreign_keys_are_enforced_and_subjects_are_unique():
    assert cap.DB.execute("PRAGMA foreign_keys").fetchone()[0] == 1

    with pytest.raises(Exception):
        cap.DB.execute("INSERT INTO enrolment VALUES (?,?,?,?,?)",
                       ("x1", "S-does-not-exist", "CS202-A", "active", cap.now()))

    subject = cap.DB.execute(
        "SELECT subject FROM account WHERE role = 'faculty'").fetchone()[0]
    with pytest.raises(Exception):
        cap.DB.execute("INSERT INTO account VALUES (?,?,?,?)",
                       ("dup@example.edu", "scrypt$00$00", subject, "student"))
    cap.DB.rollback()


# ------------------------------------------ result materialisation and unit-of-work scope
def test_execute_returns_materialised_rows_not_a_live_cursor():
    result = cap.DB.execute("SELECT section_id FROM section WHERE section_id = 'CS202-A'")
    assert not isinstance(result, sqlite3.Cursor), "a live cursor would allow unlocked reads"

    def other_thread_commits() -> None:
        # A transaction boundary on the shared connection, after the SELECT was issued.
        cap.DB.execute("INSERT OR REPLACE INTO section VALUES"
                       " ('TMP-X', 'TMP101', 'Temp', 3, 5, 'F-1')")
        cap.DB.commit()
        cap.DB.execute("DELETE FROM section WHERE section_id = 'TMP-X'")
        cap.DB.commit()

    worker = threading.Thread(target=other_thread_commits)
    worker.start()
    worker.join()

    row = result.fetchone()
    assert row is not None and row["section_id"] == "CS202-A"
    assert [r["section_id"] for r in result.fetchall()] == ["CS202-A"]
    assert [r["section_id"] for r in result] == ["CS202-A"]


def test_unit_of_work_rolls_back_on_exception():
    email = f"leak-{secrets.token_hex(4)}@example.edu"
    before = cap.DB.execute("SELECT COUNT(*) FROM account").fetchone()[0]

    with pytest.raises(cap.Conflict, match="boom"):
        with cap._unit_of_work():
            cap.DB.execute("INSERT INTO account VALUES (?,?,?,?)",
                           (email, "scrypt$00$00", "S-leak01", "student"))
            raise cap.Conflict("boom")

    assert cap.DB.in_transaction is False, "a failed unit of work must not stay open"
    assert cap.DB.execute("SELECT COUNT(*) FROM account").fetchone()[0] == before
    assert cap.DB.execute("SELECT COUNT(*) FROM account WHERE email = ?",
                          (email,)).fetchone()[0] == 0


def test_duplicate_registration_rolls_back_and_leaves_no_open_transaction():
    email = f"dup-{secrets.token_hex(4)}@example.edu"
    payload = {"email": email, "password": "a" * 14}
    assert client.post("/api/v1/auth/register", json=payload).status_code == 201
    assert cap.DB.in_transaction is False

    assert client.post("/api/v1/auth/register", json=payload).status_code == 409
    assert cap.DB.in_transaction is False, "the constraint failure left a transaction open"
    assert cap.DB.execute("SELECT COUNT(*) FROM account WHERE email = ?",
                          (email,)).fetchone()[0] == 1
    # The connection is still usable: the next unit of work commits normally.
    assert new_student()[0].startswith("S-")


def test_failed_drop_keeps_the_enrolment_and_leaves_no_open_transaction():
    _, headers = new_student()
    enrolment_id = enrol(headers)
    _, other_headers = new_student()

    assert client.delete(f"/api/v1/enrolments/{enrolment_id}",
                         headers=other_headers).status_code == 403
    assert cap.DB.in_transaction is False
    assert cap.DB.execute("SELECT status FROM enrolment WHERE enrolment_id = ?",
                          (enrolment_id,)).fetchone()["status"] == "active"


def test_rejected_grade_writes_neither_grade_nor_audit():
    _, headers = new_student()
    enrolment_id = enrol(headers)
    assert client.delete(f"/api/v1/enrolments/{enrolment_id}", headers=headers).status_code == 204

    assert client.post(f"/api/v1/enrolments/{enrolment_id}/grade",
                       json={"letter": "A"}, headers=FACULTY).status_code == 409
    assert cap.DB.in_transaction is False
    assert cap.DB.execute("SELECT COUNT(*) FROM grade WHERE enrolment_id = ?",
                          (enrolment_id,)).fetchone()[0] == 0
    assert cap.DB.execute("SELECT COUNT(*) FROM grade_audit WHERE enrolment_id = ?",
                          (enrolment_id,)).fetchone()[0] == 0


def test_grade_and_its_audit_row_commit_together():
    _, headers = new_student()
    enrolment_id = enrol(headers)
    for letter in ("B", "A"):
        assert client.post(f"/api/v1/enrolments/{enrolment_id}/grade",
                           json={"letter": letter}, headers=FACULTY).status_code == 200

    assert cap.DB.in_transaction is False
    audit = cap.DB.execute("SELECT old_letter, new_letter FROM grade_audit"
                           " WHERE enrolment_id = ? ORDER BY audit_id",
                           (enrolment_id,)).fetchall()
    assert [(r["old_letter"], r["new_letter"]) for r in audit] == [(None, "B"), ("B", "A")]
    assert cap.DB.execute("SELECT letter FROM grade WHERE enrolment_id = ?",
                          (enrolment_id,)).fetchone()["letter"] == "A"


# --------------------------------------------- the Phase 7 404 under concurrent load
def test_section_lookup_survives_concurrent_registration():
    """A live cursor could lose this lookup to another thread's COMMIT (the CI 404)."""
    cap.DB.execute("DELETE FROM enrolment WHERE section_id = 'MAT-A'")
    cap.DB.execute("INSERT OR REPLACE INTO section VALUES"
                   " ('MAT-A', 'MAT101', 'Maths', 3, 50, 'F-1')")
    cap.DB.commit()

    failures: list[tuple[int, str]] = []
    errors: list[str] = []
    lock = threading.Lock()

    def register_students() -> None:
        api = TestClient(cap.app)
        try:
            for _ in range(4):
                new_student(api)        # INSERT account + COMMIT, the interleaving write
        except Exception as exc:        # pragma: no cover - only on a real regression
            with lock:
                errors.append(repr(exc))

    def enrol_students() -> None:
        api = TestClient(cap.app)
        try:
            for _ in range(4):
                _, headers = new_student(api)
                response = api.post("/api/v1/sections/MAT-A/enrolments", headers=headers)
                if response.status_code != 201:
                    with lock:
                        failures.append((response.status_code, response.text))
        except Exception as exc:        # pragma: no cover - only on a real regression
            with lock:
                errors.append(repr(exc))

    threads = [threading.Thread(target=register_students) for _ in range(3)]
    threads += [threading.Thread(target=enrol_students) for _ in range(3)]
    for thread in threads:
        thread.start()
    for thread in threads:
        thread.join()

    assert errors == [], errors
    assert failures == [], failures
    assert cap.active_count("MAT-A") == 12


def test_concurrent_enrolment_returns_two_successes_and_six_conflicts():
    """Capacity 2, eight concurrent requests: exactly 2 x 201 and 6 x 409, never a 404."""
    cap.DB.execute("DELETE FROM enrolment WHERE section_id = 'RACE-B'")
    cap.DB.execute("INSERT OR REPLACE INTO section VALUES"
                   " ('RACE-B', 'RACE102', 'Race B', 3, 2, 'F-1')")
    cap.DB.commit()

    responses: list = []
    lock = threading.Lock()

    def attempt() -> None:
        api = TestClient(cap.app)
        _, headers = new_student(api)
        response = api.post("/api/v1/sections/RACE-B/enrolments", headers=headers)
        with lock:
            responses.append(response)

    threads = [threading.Thread(target=attempt) for _ in range(8)]
    for thread in threads:
        thread.start()
    for thread in threads:
        thread.join()

    codes = sorted(response.status_code for response in responses)
    assert codes == [201, 201, 409, 409, 409, 409, 409, 409], codes
    conflicts = [response.json() for response in responses if response.status_code == 409]
    assert all(problem["status"] == 409 for problem in conflicts)
    assert all(problem["type"].endswith("/conflict") for problem in conflicts)
    assert [problem["detail"] for problem in conflicts] == ["section is full"] * 6
    assert cap.active_count("RACE-B") == 2
    assert len(cap.DB.execute("SELECT enrolment_id FROM enrolment"
                              " WHERE section_id = 'RACE-B'").fetchall()) == 2
