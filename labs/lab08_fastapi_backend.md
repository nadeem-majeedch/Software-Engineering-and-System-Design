# Lab 08 — A Persisted, Authenticated Student API

**Module:** 08 · **Time:** 4 hours · **Weight:** 10 marks

## Objectives

1. Build a layered FastAPI application with persistence, validation and consistent errors.
2. Implement authentication and per-object authorisation correctly.
3. Use dependency injection for sessions and identity, and override it in tests.
4. Produce a test suite that covers security, not just the happy path.

## Background

Extend the enrolment API from Lab 07 into a running service. Requirements:

- register and log in a user (student or faculty);
- create and list sections (staff only);
- enrol the authenticated student in a section;
- read your own transcript; staff may read any student's transcript;
- record a grade (faculty only) with an audit record;
- all errors as problem+json; no secret in source.

## Required tools

- Python 3.10+, `fastapi`, `pydantic`, `sqlalchemy`, `pyjwt`, `httpx`, `pytest`.
- Notebook `notebooks/SE08_FastAPI_Development.ipynb`.

## Starter skeleton

```text
app/
├── main.py          # build_app(): routers, handlers
├── config.py        # Settings from environment
├── domain/          # entities + errors (no fastapi imports)
├── repositories/    # SQL only
├── services/        # use cases
└── api/v1/          # routers + deps
```

## Tasks

### Task 1 — Layering and errors (2 marks)

Implement the domain errors `NotFound`, `Conflict`, `PermissionDenied` and a single exception
handler mapping them to 404/409/403 problem+json. **Acceptance:** `grep -r "fastapi" app/domain`
returns nothing, and a 409 response has the problem+json shape.

### Task 2 — Models and validation (2 marks)

Separate input and output models. Requirements:

- `extra="forbid"` on every input model;
- email normalisation (case-insensitive, trimmed);
- password minimum length enforced in the domain, not only in the model;
- `response_model` that cannot leak `password_hash`.

Demonstrate that `{"role": "faculty"}` in a registration body returns 422.

### Task 3 — Persistence (2 marks)

Use SQLAlchemy with SQLite for development. Tables: `user`, `student`, `section`,
`enrolment` (with `UNIQUE(student_id, section_id)`), `grade`, `grade_audit`.

**Acceptance:** enrolling twice returns 409 from the constraint, not a 500; the audit table
has a row for every grade write.

### Task 4 — Authentication and authorisation (2 marks)

1. Hash passwords with `hashlib.scrypt` (salt per user, parameters stored with the hash).
2. Issue JWTs with `sub`, `role`, `iat`, `exp`; verify signature and expiry.
3. Derive identity only from the token.
4. Write an **authorisation matrix test**: for each endpoint × role, assert the expected
   status. At least one case must be a 403 (authenticated but forbidden).

### Task 5 — Tests and documentation (2 marks)

- ≥ 15 tests: validation, auth, authorisation, conflict, not-found, happy path.
- `TestClient` with a per-test database (function-scoped fixture).
- `/docs` must show security schemes and error responses; add a `description` to every route.
- A `README.md` with run instructions and the exact commands used in the demo.

## Expected results

| Check | Expected |
|---|---|
| Register with `role` in body | 422 |
| Duplicate email | 409 |
| No token on a protected route | 401 with `WWW-Authenticate` |
| Student reading another transcript | 403 |
| Faculty recording a grade | 200, audit row created |
| Enrol twice | 409 |
| `pytest -q` | all pass, no network, no external database |

## Testing instructions

```bash
pytest -q
pytest --cov=app --cov-report=term-missing
uvicorn app.main:app --reload    # then open /docs
```

Each test must create its own database. A test that depends on data left by another test will
pass alone and fail in the suite — verify by running `pytest -q -p no:randomly` and then in
reverse order.

## Deliverables

Code, tests, `README.md`, and `security-notes.md` answering: what stops mass assignment, what
stops token forgery, what stops a student reading another's transcript, and what is *not*
protected in this lab (be honest: rate limiting, token revocation, TLS termination).

## Assessment criteria

| Criterion | Marks |
|---|---|
| Layering enforced; one error mapper | 2 |
| Models validate and cannot leak secrets | 2 |
| Persistence constraints and audit trail | 2 |
| AuthN/AuthZ correct with a matrix test | 2 |
| Tests meaningful; docs honest about gaps | 2 |

## Extension activities

1. Add refresh tokens with rotation and revocation, and explain the storage requirement.
2. Add optimistic concurrency to grade updates (`If-Match` with a version) and return 412 on
   a stale write.
3. Add structured logging with a request id and a timing middleware; show p95 per route.
