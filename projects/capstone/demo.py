"""Capstone demonstration script: one command, no server required.

Run with:  python -m projects.capstone.demo

It exercises the same paths the rubric asks for during the live demonstration, using
TestClient so it works on a machine with no open ports and no browser.
"""

from __future__ import annotations

from fastapi.testclient import TestClient

from projects.capstone.app import app

PASSWORD = "capstone-demo-password"


def main() -> None:
    client = TestClient(app)

    print("health           :", client.get("/healthz").json())
    print("section          :", client.get("/api/v1/sections").json()[0])

    registered = client.post("/api/v1/auth/register",
                             json={"email": "hina@example.edu", "password": PASSWORD})
    print("register         :", registered.status_code, registered.json())

    escalated = client.post("/api/v1/auth/register",
                            json={"email": "x@example.edu", "password": PASSWORD,
                                  "role": "faculty"})
    print("mass assignment  :", escalated.status_code, "(422 = role rejected)")

    student = client.post("/api/v1/auth/login",
                          json={"email": "hina@example.edu", "password": PASSWORD}).json()
    sh = {"Authorization": f"Bearer {student['access_token']}"}

    created = client.post("/api/v1/sections/CS201-A/enrolments", headers=sh)
    print("enrol            :", created.status_code, created.json())
    enrolment_id = created.json()["enrolment_id"]

    print("duplicate enrol  :", client.post("/api/v1/sections/CS201-A/enrolments",
                                            headers=sh).status_code)
    print("student grading  :", client.post(f"/api/v1/enrolments/{enrolment_id}/grade",
                                            json={"letter": "A"}, headers=sh).status_code)

    faculty = client.post("/api/v1/auth/login",
                          json={"email": "faculty@example.edu", "password": PASSWORD}).json()
    fh = {"Authorization": f"Bearer {faculty['access_token']}"}

    print("faculty grading  :", client.post(f"/api/v1/enrolments/{enrolment_id}/grade",
                                            json={"letter": "A"}, headers=fh).status_code)
    print("transcript       :", client.get("/api/v1/students/me/transcript", headers=sh).json())
    print("audit trail      :", client.get(f"/api/v1/audit/{enrolment_id}", headers=fh).json())
    print("drop             :", client.delete(f"/api/v1/enrolments/{enrolment_id}",
                                              headers=sh).status_code)
    print("re-enrol         :", client.post("/api/v1/sections/CS201-A/enrolments",
                                            headers=sh).status_code,
          "(201 = partial unique index works)")
    print("no token         :", client.get("/api/v1/students/me/transcript").status_code)


if __name__ == "__main__":
    main()
