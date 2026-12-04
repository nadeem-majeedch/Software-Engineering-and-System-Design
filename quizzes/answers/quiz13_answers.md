# Quiz 13 — Answer Key (instructor only)

## Part A

| Q | Answer | Why |
|---|---|---|
| 1 | **b** | Only the database can arbitrate concurrent writers. |
| 2 | **b** | Inward dependencies. |
| 3 | **b** | Mass assignment defence. |
| 4 | **b** | Authorisation failure. |
| 5 | **b** | Derived state drifts. |
| 6 | **b** | The constraint is blind to `status`; use a partial unique index. |
| 7 | **b** | Latency and rollback decoupling. |
| 8 | **b** | Banker's rounding vs half-up at exact halves. |
| 9 | **b** | Swallowed errors. |
| 10 | **b** | An irreversible, consequential decision. |

## Part B — Model answers

**B1.** Provable: that a grade-change record exists with actor, old value, new value and timestamp,
and whether it was changed (if you stored old/new). Not provable: that the student was *notified*,
or that the change was authorised correctly if the actor field can be forged or the process
bypassed the API. Add: an `actor_role` plus a `request_id` and a hash-chained previous value, so
tampering with the audit table is detectable.

**B2.** With the reference design, the capacity check and insert are in one transaction, so exactly
30 succeed and the rest receive 409 with "section is full" — correct, but 2 000 concurrent writers
contend on one row, so p95 rises sharply (queueing) and some requests time out. A queue per
section (durable, with positions) makes the outcome deterministic and the UX honest ("you are
number 812"); the cost is eventual confirmation and more infrastructure.

**B3.** (a) `extra="forbid"` on the request model, so `role` is rejected with 422; (b) authorisation
derives the role from the verified token, so a body field is ignored anyway. The earlier test: an
authorisation matrix (endpoint × role) plus a mass-assignment test asserting 422. Full marks for
noting the defences are independent.

**B4.** Changes: an `auth` adapter (OIDC/SAML client), the token verification dependency, and the
user-provisioning path (mapping the SSO subject to a local `student_id`). Does not change: domain
rules, services, repositories, most tests — they take an identity, not a login form. The local
`account` table is retired for passwords (keep a mapping table `subject → student_id`, plus roles
from the IdP), with a migration for existing users.

**B5.** The demo (and possibly the app) shares one persistent database with tests, so state leaks
between runs and between tests. Fix: tests get a function-scoped database (in-memory or a temp
file) created and dropped per test, seeded by a fixture; the demo script creates its own data with
unique identifiers (or runs against a fresh file). Add a test that asserts the suite passes on a
clean checkout — which is what CI already does.
