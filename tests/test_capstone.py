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
import threading

import jwt
import pytest
from fastapi.testclient import TestClient

from projects.capstone import app as cap

client = TestClient(cap.app)
FACULTY = {"Authorization": f"Bearer {cap.make_token('F-1', 'faculty')}"}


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
                        "not-the-signing-key", algorithm="HS256")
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
