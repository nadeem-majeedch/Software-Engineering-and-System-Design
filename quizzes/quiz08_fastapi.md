# Quiz 08 — Backend Development with FastAPI

**Module 08 · 10 MCQs + 5 scenario questions · 20 minutes · Open book**

## Part A — Multiple choice

**1.** In Pydantic v2, `extra="forbid"` on a request model:
(a) rejects unknown fields with 422 (b) silently ignores unknown fields (c) allows extra fields
(d) removes them before validation

**2.** `response_model` is important because it:
(a) speeds up queries (b) filters the serialised output so fields like `password_hash` cannot
leak (c) validates the database (d) replaces tests

**3.** Authenticating a user answers:
(a) what they may do (b) who they are (c) whether the payload is valid (d) whether the resource
exists

**4.** The role used for authorisation must come from:
(a) the request body (b) a query parameter (c) the verified token claims (d) the `User-Agent`

**5.** `Depends` is used for:
(a) database migrations (b) shared request logic such as sessions and current user (c) static
files (d) logging configuration only

**6.** Raising `HTTPException` from domain logic is discouraged because:
(a) it is slow (b) it couples business rules to the web framework and blocks testing without HTTP
(c) it cannot carry a status code (d) it breaks OpenAPI

**7.** A `yield` dependency is used so that:
(a) the request runs faster (b) cleanup (e.g. closing a session) happens after the response
(c) the function can be async (d) exceptions are swallowed

**8.** An in-memory SQLite database used by `TestClient` needs `check_same_thread=False` because:
(a) SQLite is not thread-safe at all (b) sync endpoints run in a worker thread (c)
`TestClient` is async (d) FastAPI requires it

**9.** A JWT that is **signed** is:
(a) encrypted (b) tamper-evident but readable by anyone (c) valid forever (d) anonymous

**10.** The correct way to keep the JWT secret is:
(a) a constant in `config.py` (b) an environment variable or secret manager with no default in
code (c) a comment in `main.py` (d) the database

## Part B — Scenario questions

**B1.** A student can change their own grade by sending `{"letter": "A", "role": "faculty"}`.
Explain the two independent defences that should have stopped it, and the test that would have
caught it.

**B2.** Your API returns 500 when a duplicate email is registered. Describe the correct handling
end to end: where the error is detected, where it is translated, and what the client sees.

**B3.** Explain why a `POST /enrolments` handler should not contain the capacity rule, using the
concept of testability and the layered design.

**B4.** You must add pagination to `GET /students`. Describe the changes to model, dependency and
response, and one test for the boundary.

**B5.** A colleague stores the JWT signing secret as a default value in `Settings` "so tests
work". Give two consequences and the correct approach for tests.
