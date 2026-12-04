# Software Testing Reference

## 1. Vocabulary

| Term | Meaning |
|---|---|
| Error / fault / failure | human mistake → defect in code → observable wrong behaviour |
| Verification | "did we build the product right?" (against the spec) |
| Validation | "did we build the right product?" (against the need) |
| Test oracle | how you decide the observed result is correct |
| Test double | any stand-in for a real dependency (stub, mock, fake, spy) |
| Flaky test | passes and fails without code changes — always a defect in the test |

## 2. Levels

| Level | Scope | Speed | Who writes |
|---|---|---|---|
| Unit | one function/class, no I/O | ms | developer |
| Integration | module + real-ish dependency (DB, HTTP) | 100 ms–s | developer |
| System | whole system, one scenario | s–min | QA |
| Acceptance | business scenario, user terms | min | QA with business |
| Regression | re-run of existing tests after change | — | automated |

**The pyramid:** many unit, fewer integration, few end-to-end. An inverted pyramid (mostly
E2E) is slow, flaky, and tells you little about where the bug is.

## 3. Black-box techniques

| Technique | Use when | Example |
|---|---|---|
| Equivalence partitioning | inputs form classes with same behaviour | age: <0 invalid, 0–17 minor, 18+ adult |
| Boundary-value analysis | class boundaries are where bugs live | test 17, 18, 19 — not 25 |
| Decision table | combinations of conditions | discount rules with 3 conditions |
| Pairwise | many parameters, too many combinations | test all pairs, not all tuples |
| State transition | behaviour depends on history | order: draft→paid→shipped |
| Use-case/scenario | end-to-end business flows | enrol, drop, re-enrol |

**BVA is the highest-yield technique per minute** and is the one most often skipped.

## 4. White-box and coverage

| Coverage | Measures | Blind spot |
|---|---|---|
| Statement | lines executed | `if` branches not taken |
| Branch/decision | both outcomes of each condition | combinations |
| Condition | each boolean sub-expression | interactions |
| Path | all paths | infeasible paths inflate targets |
| Mutation score | do tests *detect* injected faults? | slow; the honest metric |

**Coverage is a lower bound, not a goal.** 100 % statement coverage with no assertions is
a suite that tests nothing. State the target as "≥ 80 % branch on domain modules, with
every error path asserted".

## 5. TDD and BDD

**TDD cycle:** red (a failing test for the next behaviour) → green (simplest code that
passes) → refactor (with tests green). The value is *design pressure*: untestable code
forces you to change the design, which is usually the right change.

**BDD:** express behaviour in domain language (`Given a full section / When a student
enrols / Then they receive 409`). pytest-bdd exists; plain descriptive test names achieve
most of the benefit.

## 6. Test doubles

| Double | What it does | Use for |
|---|---|---|
| Stub | returns canned data | happy paths, error branches |
| Mock | records calls, asserts interactions | verifying a side effect happened |
| Fake | working lightweight implementation (in-memory repo) | integration-ish unit tests |
| Spy | wraps the real object, records | partial verification |
| Dummy | placeholder, never used | required parameters |

**Prefer fakes over mocks.** A fake repository tests your logic against real behaviour; a
mock tests your code against your assumptions about a library. Over-mocking produces
suites that pass while the system is broken.

## 7. pytest essentials

```python
import pytest


@pytest.fixture
def section():
    return Section("S", course, "2026-Fall", capacity=1, instructor="F")


def test_full_section_rejects_enrolment(section):
    section.enrol("s1")
    with pytest.raises(Conflict, match="full"):
        section.enrol("s2")


@pytest.mark.parametrize("credits,letter,expected", [
    (3, "A", Decimal("4.00")),
    (3, "B", Decimal("3.00")),
])
def test_gpa(credits, letter, expected):
    assert gpa([(credits, letter)]) == expected
```

| Command | Purpose |
|---|---|
| `pytest -q` | quiet run |
| `pytest -x` | stop at first failure |
| `pytest --lf` | re-run last failures |
| `pytest -k "gpa and not slow"` | select by name |
| `pytest --cov=pkg --cov-report=term-missing` | coverage with uncovered lines |
| `pytest -p no:randomly` | disable ordering plugins when debugging |

## 8. Writing a test that will still be useful in a year

1. **Name it as a sentence**: `test_enrolment_rejected_when_section_full`.
2. **Arrange–Act–Assert**, one behaviour per test.
3. **Assert on behaviour the caller depends on** (error type, status code), not internal
   fields.
4. **No sleeps.** Inject a clock; use `freezegun` if you must.
5. **Deterministic data** — seed randomness, no `datetime.now()` in assertions.
6. **One reason to fail.** A test with five assertions fails five ways and diagnoses none.
7. **Test the failure paths**: invalid input, permission denied, empty collection,
   dependency timeout.

## 9. CI gates that are worth the time

```yaml
- run: pytest -q --cov --cov-fail-under=80
- run: ruff check .          # or flake8
- run: python tools/build_notebooks.py --check
```

Fast, deterministic checks on every push. Slow suites run nightly. A gate that is flaky
gets disabled within a month, so treat flakiness as a P1 bug.

## 10. Common mistakes

| Mistake | Consequence |
|---|---|
| Testing implementation details | every refactor breaks the suite |
| Asserting nothing ("smoke test") | green suite, broken product |
| Mocking everything | tests pass, integration fails |
| Shared mutable fixtures | order-dependent failures |
| Coverage as the target | assertion-free tests to hit the number |
| Only happy paths | production breaks on the first invalid input |
| Ignoring a flaky test | the suite stops being trusted |
