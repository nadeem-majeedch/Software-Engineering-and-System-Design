# Module 08 — Assignments

---

## Assignment 8.1 — A Role-Secured Resource (basic)

**Time:** 3 hours · **CLO5** · **Deliverable:** `a81/` + `a81_notes.md`

### Tasks

1. **Endpoint (2 marks).** Implement `PATCH /students/{id}` allowing a student to change their own
   `full_name` and `programme` only, and staff to change any student's `programme`.
2. **Validation (2 marks).** Length bounds, no digits in names, programme must be from a fixed list,
   `extra="forbid"`, and a 422 body naming the offending field.
3. **Authorisation (3 marks).** Derive identity from the token only. Return 403 for a student
   editing another student, 401 without a token. Write an endpoint × role matrix test.
4. **Audit (2 marks).** Record who changed what, when, old and new values. Show the rows after two
   updates.
5. **Docs (1 mark).** Describe the endpoint's security in `/docs`, including the failure responses.

### Rubric

| Criterion | Marks | Full marks |
|---|---|---|
| Endpoint behaviour | 2 | correct field-level permissions |
| Validation | 2 | bounds + enum + forbid extra |
| Authorisation | 3 | token-only identity; matrix test |
| Audit | 2 | complete rows with old/new |
| Docs | 1 | security and failures documented |

---

## Assignment 8.2 — Production Hardening Review (advanced)

**Time:** 4–5 hours · **CLO5** · **Deliverable:** `a82_review.md` + patches

### Scenario

You are given a FastAPI service that "works in the demo". Harden it for production; you may use the
course's `examples/fastapi/` code as the starting point.

### Tasks

1. **Audit (3 marks).** Find and document **eight** issues across: secrets in code, missing
   timeouts, unsafe defaults, missing authorisation, leaking fields, unbounded queries, missing rate
   limits, and error leakage. For each: file/line, risk, and severity.
2. **Fix (3 marks).** Fix five, each with a test that fails before and passes after (for the
   security ones, the test asserts the refusal).
3. **Configuration (2 marks).** Move all configuration to the environment with no insecure
   defaults; prove the app refuses to start without the JWT secret.
4. **Operations (2 marks).** Add `/healthz` and `/readyz`, structured logging with a request id, and
   a timing middleware that reports p95 per route.

### Rubric

| Criterion | Marks | Full marks |
|---|---|---|
| Audit | 3 | eight real issues with risk and severity |
| Fixes with tests | 3 | each proven, including refusals |
| Configuration | 2 | no insecure default; startup fails loudly |
| Operations | 2 | health, correlation id, per-route timing |

### Extension

Add a rate limiter (shared state) and a test that the 429 carries `Retry-After`.
