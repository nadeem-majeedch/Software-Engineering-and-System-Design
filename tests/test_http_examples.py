"""HTTP contract tests for the FastAPI examples.

These assert the properties the notebooks document: status codes, error shape,
conditional requests, validation and authentication. They are the tests a reviewer
would ask for, not just happy-path smoke tests.
"""

from __future__ import annotations

import pytest
from fastapi.testclient import TestClient

from examples.fastapi.student_api.main import app as student_app
from examples.rest_api.app import COURSES, app as course_app


@pytest.fixture()
def courses() -> TestClient:
    COURSES.clear()
    return TestClient(course_app)


@pytest.fixture()
def students() -> TestClient:
    return TestClient(student_app)


def test_create_returns_201_with_location(courses):
    response = courses.post("/api/v1/courses",
                            json={"code": "CS201", "title": "Data Structures", "credits": 3})
    assert response.status_code == 201
    assert response.headers["location"] == f"/api/v1/courses/{response.json()['id']}"


def test_duplicate_code_is_409(courses):
    payload = {"code": "CS201", "title": "Data Structures", "credits": 3}
    assert courses.post("/api/v1/courses", json=payload).status_code == 201
    second = courses.post("/api/v1/courses", json={**payload, "title": "Again"})
    assert second.status_code == 409
    assert second.headers["content-type"].startswith("application/problem+json")


def test_missing_course_is_404(courses):
    assert courses.get("/api/v1/courses/nope").status_code == 404


def test_bad_code_format_is_422(courses):
    response = courses.post("/api/v1/courses",
                            json={"code": "cs201", "title": "Lowercase", "credits": 3})
    assert response.status_code == 422


def test_page_size_is_bounded(courses):
    assert courses.get("/api/v1/courses?page_size=5000").status_code == 422
    assert courses.get("/api/v1/courses?page_size=100").status_code == 200


def test_etag_yields_304(courses):
    created = courses.post("/api/v1/courses",
                           json={"code": "CS202", "title": "Databases", "credits": 3}).json()
    tag = courses.get(f"/api/v1/courses/{created['id']}").headers["etag"]
    assert courses.get(f"/api/v1/courses/{created['id']}",
                       headers={"If-None-Match": tag}).status_code == 304


def test_delete_then_get_is_404(courses):
    created = courses.post("/api/v1/courses",
                           json={"code": "CS203", "title": "Networks", "credits": 3}).json()
    assert courses.delete(f"/api/v1/courses/{created['id']}").status_code == 204
    assert courses.get(f"/api/v1/courses/{created['id']}").status_code == 404


# --- student API ----------------------------------------------------------------


PASSWORD = "a-very-long-password"


def register(students: TestClient, email: str) -> str:
    response = students.post("/api/v1/auth/register",
                             json={"email": email, "full_name": "Hina Raza",
                                   "password": PASSWORD})
    assert response.status_code == 201, response.text
    return response.json()["student_id"]


def login(students: TestClient, email: str) -> dict:
    token = students.post("/api/v1/auth/login",
                          json={"email": email, "password": PASSWORD}).json()["access_token"]
    return {"Authorization": f"Bearer {token}"}


def test_register_rejects_unknown_fields(students):
    response = students.post("/api/v1/auth/register",
                             json={"email": "x@example.edu", "full_name": "X Y",
                                   "password": PASSWORD, "role": "admin"})
    assert response.status_code == 422


def test_duplicate_email_is_409(students):
    register(students, "dup@example.edu")
    second = students.post("/api/v1/auth/register",
                           json={"email": "dup@example.edu", "full_name": "Other",
                                 "password": PASSWORD})
    assert second.status_code == 409


def test_wrong_password_is_401(students):
    register(students, "pw@example.edu")
    response = students.post("/api/v1/auth/login",
                             json={"email": "pw@example.edu", "password": "wrong-password"})
    assert response.status_code == 401


def test_enrolment_requires_a_token(students):
    assert students.post("/api/v1/enrolments", json={"code": "CS201"}).status_code == 401


def test_enrolment_is_idempotent_by_rejection(students):
    register(students, "enrol@example.edu")
    headers = login(students, "enrol@example.edu")
    assert students.post("/api/v1/enrolments", json={"code": "CS201"},
                         headers=headers).status_code == 201
    assert students.post("/api/v1/enrolments", json={"code": "CS201"},
                         headers=headers).status_code == 409


def test_unknown_course_is_404(students):
    register(students, "nope@example.edu")
    headers = login(students, "nope@example.edu")
    response = students.post("/api/v1/enrolments", json={"code": "CS999"}, headers=headers)
    assert response.status_code == 404


def test_transcript_is_scoped_to_the_token(students):
    register(students, "scoped@example.edu")
    headers = login(students, "scoped@example.edu")
    students.post("/api/v1/enrolments", json={"code": "CS202"}, headers=headers)
    body = students.get("/api/v1/students/me/enrolments", headers=headers).json()
    assert [row["code"] for row in body["enrolments"]] == ["CS202"]
