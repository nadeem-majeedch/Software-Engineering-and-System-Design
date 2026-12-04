# Quiz 06 — Software Testing and Quality Assurance

**Module 06 · 10 MCQs + 5 scenario questions · 20 minutes · Open book**

## Part A — Multiple choice

**1.** Verification answers:
(a) "did we build the right product?" (b) "did we build the product right?" (c) "is it fast
enough?" (d) "will users like it?"

**2.** Boundary-value analysis is high-yield because:
(a) it tests more inputs (b) defects cluster at boundaries between equivalence classes (c) it
needs no oracle (d) it replaces unit tests

**3.** For an input valid in `1..100`, the *most* valuable four test values are:
(a) 10, 20, 30, 40 (b) 0, 1, 100, 101 (c) 50, 51, 52, 53 (d) 1, 50, 99, 100

**4.** 100 % statement coverage with no assertions means:
(a) the code is correct (b) the suite proves little (c) mutation score is 100 % (d) branch
coverage is 100 %

**5.** A **fake** differs from a **mock** in that a fake:
(a) records calls for assertions (b) is a working lightweight implementation (c) always raises
(d) is only for HTTP

**6.** A test that passes alone but fails in the suite indicates:
(a) a slow test (b) shared mutable state between tests (c) missing coverage (d) a network call

**7.** TDD's main design benefit is:
(a) fewer lines of code (b) untestable designs become obvious and get changed early (c) no need
for integration tests (d) faster CI

**8.** Which is a non-functional test?
(a) enrolling a student succeeds (b) the API returns 409 on a full section (c) p95 latency stays
under 400 ms at 2 000 users (d) the transcript lists three courses

**9.** A decision-table test is most useful when:
(a) there is one input (b) behaviour depends on combinations of conditions (c) the code is
recursive (d) performance matters

**10.** The correct response to a flaky test is:
(a) rerun until green (b) delete it (c) treat it as a defect and fix the non-determinism (d) mark
it skipped permanently

## Part B — Scenario questions

**B1.** You must test a `discount(total, customer_type, is_first_order)` function. Describe how
you would derive cases with a decision table, and how many cases you would keep.

**B2.** A team has 400 end-to-end tests that take 90 minutes and fail randomly. Diagnose the
problem using the test pyramid, and state the migration plan.

**B3.** Explain why "increase coverage to 100 %" is not a quality goal, and propose a better
target with a measurement.

**B4.** Your service calls a payment provider. Write the three tests you would insist on, and say
for each whether you would use a fake, a stub, or a real sandbox.

**B5.** A defect reached production in code that had 95 % coverage. Give two plausible
explanations and how you would detect which one it was.
