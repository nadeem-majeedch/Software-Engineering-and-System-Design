# Quiz 06 — Answer Key (instructor only)

## Part A

| Q | Answer | Why |
|---|---|---|
| 1 | **b** | Verification = against the specification. |
| 2 | **b** | Off-by-one and comparison errors concentrate at edges. |
| 3 | **b** | 0 and 101 are invalid; 1 and 100 are the valid edges. |
| 4 | **b** | Executed code with no assertions proves nothing. |
| 5 | **b** | Fakes are working implementations; mocks assert interactions. |
| 6 | **b** | State leakage between tests. |
| 7 | **b** | Design pressure is the durable benefit. |
| 8 | **c** | It is a performance property with a measure. |
| 9 | **b** | Combinations of conditions. |
| 10 | **c** | Flakiness is a defect in the test or the system under test. |

## Part B — Model answers

**B1.** Conditions: `customer_type` ∈ {student, staff, other}, `is_first_order` ∈ {true, false},
`total` boundary (0, small, large). A full table gives 3 × 2 = 6 rule rows, plus boundary cases
for `total` (e.g. 0, 1, and a value above any threshold) — typically 8–10 cases. Keep one case per
distinct rule plus boundaries; do not keep the 2^N Cartesian product if many combinations are
infeasible. Award marks for naming the conditions and reducing sensibly.

**B2.** Inverted pyramid: too many slow, brittle end-to-end tests and too few unit tests, so
failures are hard to localise and infrastructure flakiness dominates. Migration: (1) quarantine
and fix or delete flaky ones (they mask real failures); (2) for each E2E scenario, push assertions
down into unit/integration tests for the same behaviour; (3) keep a handful of critical
end-to-end journeys; (4) add contract tests at service boundaries; (5) target a fast suite
(under 5 minutes) on every push, with the long suite nightly.

**B3.** Coverage measures execution, not verification: it can be raised with assertion-free tests,
generated tests, or by deleting code. Better: mutation score on domain modules, plus a rule that
every error path has an assertion, plus coverage **of changed lines** in review. Example target:
"≥ 80 % branch coverage on domain/ and 0 surviving mutants in the pricing rules".

**B4.** (1) Successful charge with a **fake** provider (deterministic, asserts idempotency key
use); (2) declined card with a **stub** that returns `declined` (asserts the order state and that
no retry storm occurs); (3) an end-to-end smoke test against the provider's **sandbox** before
release (asserts credentials, TLS, and the real response shape). Full marks for matching the
double to the risk, and for noting sandbox tests are slow and must not run on every push.

**B5.** (a) The covered line was executed but the assertion was weak/absent for that behaviour
(missing oracle); (b) the defect was in an uncovered *combination* (branch/path) or in
configuration, not code. Detect: check whether the failing behaviour has an assertion at all
(mutation testing shows this), and inspect branch coverage for the decision, not just line
coverage. Also check whether the defect involves config, data, or a dependency version.
