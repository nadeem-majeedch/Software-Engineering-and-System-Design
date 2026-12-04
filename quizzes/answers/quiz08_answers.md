# Quiz 08 — Answer Key (instructor only)

## Part A

| Q | Answer | Why |
|---|---|---|
| 1 | **a** | Unknown fields produce 422 `extra_forbidden`. |
| 2 | **b** | Output filtering; prevents accidental disclosure. |
| 3 | **b** | Authentication = identity. |
| 4 | **c** | Verified claims only; body/query are attacker-controlled. |
| 5 | **b** | Shared logic and per-request resources, overridable in tests. |
| 6 | **b** | Domain must be usable without the framework. |
| 7 | **b** | Teardown after the response. |
| 8 | **b** | Starlette runs sync endpoints in a threadpool. |
| 9 | **b** | Signed ≠ encrypted. |
| 10 | **b** | Env/secret manager; no insecure default. |

## Part B — Model answers

**B1.** (a) `extra="forbid"` rejects the unknown `role` field with 422; (b) authorisation derives
the role from the verified token, so even a stored `role` from the body would be ignored. The test:
an authorisation matrix (endpoint × role) plus a request that includes `role` and asserts 422, and
a test that a student token gets 403 on the grade endpoint. Full marks for identifying that the
defences are independent (both would have to fail).

**B2.** Detected by the database (unique constraint) when the repository inserts; translated by
the **repository** into a domain `Conflict`; mapped by the single exception handler to 409 with
problem+json (`type`, `title`, `detail`, `instance`). The client sees a stable error shape it can
branch on, and the server logs the event without a stack trace. A 500 means an unmapped
constraint escaped the boundary.

**B3.** The rule is a domain rule; putting it in the handler means it can only be tested through
HTTP (slow, and asserting on JSON instead of behaviour), and it will be duplicated when a second
interface (CLI, worker, batch import) needs the same rule. In the layered design the service owns
the rule, the repository enforces the constraint, and the handler only validates, calls, and
returns.

**B4.** Model: `page` (≥ 1) and `page_size` (1..100) as query parameters, ideally with `Annotated`
and `Query(ge=, le=)`; dependency: a `Pagination` dependency that parses and validates once;
response: an envelope with `items`, `page`, `page_size`, `total` (or `next_cursor`). Boundary
tests: `page_size=0` → 422, `page_size=100` → 200, `page_size=101` → 422, and the last page
returning fewer than `page_size` items.

**B5.** Consequences: (a) the default ships to production, so tokens can be forged by anyone who
reads the repository; (b) tests exercise a code path that production never takes, hiding the
missing-configuration failure. Correct approach: no default; tests inject the secret via
environment/monkeypatch or construct `Settings(jwt_secret="test-only")` explicitly, and one test
asserts that starting without the variable fails.
