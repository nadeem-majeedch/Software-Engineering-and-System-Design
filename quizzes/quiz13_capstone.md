# Quiz 13 — Integrated Capstone

**Module 13 · 10 MCQs + 5 scenario questions · 20 minutes · Open book**

## Part A — Multiple choice

**1.** "No section may be oversold under concurrent enrolment" is enforced reliably by:
(a) a service-layer check (b) a database constraint plus an in-transaction capacity check
(c) a process lock (d) a longer timeout

**2.** In a layered design, the correct dependency direction is:
(a) domain → routers (b) routers → services → repository interfaces → database (c) database →
services (d) any direction with type hints

**3.** `extra="forbid"` on a request model prevents:
(a) SQL injection (b) clients sending fields such as `role` that the server must not accept
(c) duplicate requests (d) large payloads

**4.** A `403` means:
(a) not authenticated (b) authenticated but not permitted (c) resource missing (d) payload invalid

**5.** Storing a derived `enrolled_count` column risks:
(a) slower reads only (b) the count disagreeing with membership (c) losing the audit trail
(d) nothing

**6.** With soft-deleted enrolments, a plain `UNIQUE(student_id, section_id)` prevents:
(a) dropping (b) re-enrolling after a drop (c) grading (d) capacity checks

**7.** Publishing a domain event instead of sending email inline mainly:
(a) reduces code (b) removes external-system latency and failure from the request path (c) improves
security (d) removes the need for tests

**8.** `ROUND_HALF_UP` is specified explicitly because:
(a) `Decimal` requires it (b) Python's default is banker's rounding, which differs at exact halves
(c) it is faster (d) floats cannot round

**9.** A test asserting a `Conflict` is raised (rather than a boolean) protects against:
(a) slow tests (b) an error being silently swallowed (c) import errors (d) database locks

**10.** The best ADR candidate is:
(a) renaming a variable (b) choosing how capacity is enforced (c) adding a docstring
(d) formatting a query

## Part B — Scenario questions

**B1.** A student claims their grade changed without notice. Using an audit table, state exactly
what you can prove, what you cannot, and one field you would add to make it provable.

**B2.** Registration day: 2 000 students POST to enrol in a 30-seat section. Predict the behaviour
of the reference design, then state whether you would add a queue and what the user sees.

**B3.** A penetration test shows a student can set `role` in the registration payload. Name the two
defences that should have caught it and the test that would have caught it earlier.

**B4.** The university mandates institutional SSO. Which layers change, which do not, and what
happens to the local `account` table?

**B5.** Your capstone's test suite passes but the demo fails because the database still contains
data from yesterday's run. Explain the design mistake and the fix, with the fixture you would use.
