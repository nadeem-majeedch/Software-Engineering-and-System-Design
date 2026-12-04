# Capstone Demonstration

Two ways to demonstrate: the script (no server, no ports) and the live API.

## 1. Script (recommended for marking)

```bash
python -m projects.capstone.demo
```

**Actual output** from a run in the course environment (Python 3.12, FastAPI 0.165,
macOS/Linux/Windows produce the same lines; UUID-like ids differ per run):

```text
health           : {'status': 'ok'}
section          : {'section_id': 'CS201-A', 'course': 'CS201', 'title': 'Data Structures', 'credits': 3, 'capacity': 2, 'instructor': 'F-1', 'enrolled': 0, 'seats_left': 2}
register         : 201 {'subject': 'S-087171f4', 'role': 'student'}
mass assignment  : 422 (422 = role rejected)
enrol            : 201 {'enrolment_id': 'e6e97fc7f8d9'}
duplicate enrol  : 409
student grading  : 403
faculty grading  : 200
transcript       : {'courses': [{'course': 'CS201', 'credits': 3, 'letter': 'A'}], 'gpa': '4.00'}
audit trail      : [{'audit_id': 1, 'enrolment_id': 'e6e97fc7f8d9', 'old_letter': None, 'new_letter': 'A', 'actor': 'F-1', 'at': '2026-12-03T11:46:40Z'}]
drop             : 204
re-enrol         : 201 (201 = partial unique index works)
no token         : 401
```

What each line proves, in the order the rubric asks:

| Line | Property |
|---|---|
| `health` | service is up and routes are registered |
| `section` | occupancy is derived from enrolments, not a stored counter |
| `register` | self-registration creates students only |
| `mass assignment 422` | `extra="forbid"` blocks privilege escalation via `role` |
| `enrol 201` | happy path with a resource id |
| `duplicate enrol 409` | the constraint is enforced and translated to a domain conflict |
| `student grading 403` | authorisation is separate from authentication |
| `faculty grading 200` | the same request succeeds for the right role |
| `transcript gpa 4.00` | credit-weighted GPA with `Decimal` |
| `audit trail` | actor, timestamp, old and new value recorded |
| `drop 204` / `re-enrol 201` | soft delete plus the **partial** unique index |
| `no token 401` | protected route refuses anonymous access |

## 2. Live API

```bash
uvicorn projects.capstone.app:app --reload
```

Open <http://127.0.0.1:8000/docs> and use **Authorize** with a token from
`POST /api/v1/auth/login`. The demo faculty account is seeded:

| Field | Value |
|---|---|
| email | `faculty@example.edu` |
| password | `capstone-demo-password` (override with `CAPSTONE_FACULTY_PASSWORD`) |

Equivalent `curl` walkthrough:

```bash
curl -s localhost:8000/healthz
curl -s -X POST localhost:8000/api/v1/auth/register \
     -H 'Content-Type: application/json' \
     -d '{"email":"hina@example.edu","password":"capstone-demo-password"}'
TOKEN=$(curl -s -X POST localhost:8000/api/v1/auth/login \
     -H 'Content-Type: application/json' \
     -d '{"email":"hina@example.edu","password":"capstone-demo-password"}' | python -c 'import json,sys;print(json.load(sys.stdin)["access_token"])')
curl -s -i -X POST localhost:8000/api/v1/sections/CS201-A/enrolments -H "Authorization: Bearer $TOKEN"
```

## 3. Tests

```bash
pytest -q tests/
```

## 4. Known limitations to state at the demonstration

- SQLite in memory: data is lost on restart (no migrations, no pooling).
- No outbox: notifications are not implemented in this reference.
- No prerequisites, no pagination on rosters.
- No token revocation or refresh; `CAPSTONE_SECRET` is regenerated per process unless set.
- Capacity is enforced per section inside the transaction, but there is no queue, so
  registration-week contention is a demo, not a load test.

Being explicit about these is part of criterion 10 in `assessments/capstone_rubric.md`.
