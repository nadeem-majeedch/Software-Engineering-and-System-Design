# Lab 06 — A Test Suite That Finds Real Defects

**Module:** 06 · **Time:** 3 hours · **Weight:** 10 marks

## Objectives

1. Apply equivalence partitioning and boundary-value analysis to derive cases systematically.
2. Write unit and integration tests with pytest, using fixtures and parametrisation.
3. Use a fake and a mock appropriately, and explain when each is wrong.
4. Measure coverage and mutation score, and interpret the difference.

## Background

The function below computes a late-return fine for a library. It was written quickly and is
believed to be correct.

```python
from datetime import date


def fine(due: date, returned: date, replacement_value: int = 5000) -> int:
    """Fine in minor units: 50 per day late, capped at the replacement value."""
    days = (returned - due).days
    if days <= 0:
        return 0
    return min(days * 50, replacement_value)
```

## Required tools

- Python 3.10+, `pytest`, `pytest-cov`, `coverage`.
- Notebook `notebooks/SE06_Software_Testing.ipynb`.

## Tasks

### Task 1 — Partition the input space (2 marks)

Derive equivalence classes for `days` (negative, zero, positive, capped). Tabulate them with
one representative value each, then derive the **boundary** cases: `days = -1, 0, 1`, and the
day where the cap starts to bite. Compute that boundary value yourself and show the
arithmetic — do not guess.

### Task 2 — Write the tests (2 marks)

Implement at least 12 tests using `@pytest.mark.parametrize` where it reduces duplication.
Include: boundaries, the cap, the default replacement value, and one test that documents the
behaviour for a **returned-before-due** date.

### Task 3 — Find the defect (2 marks)

The function has a defect that boundary testing exposes. Write a test that fails, explain in
one paragraph why the code is wrong, fix it, and keep the failing test as a regression test.
Also state which *other* inputs the same defect affected.

### Task 4 — Test doubles (2 marks)

Add a `LoanService` that uses `fine()` and a `NotificationSender` port. Write:

1. a **fake** sender (records messages in a list) used for most tests;
2. a **mock** used for exactly one interaction assertion (`send` was called once with the
   expected recipient).

Then explain in ≤ 80 words why the mock is used only once and not everywhere.

### Task 5 — Coverage and mutation (2 marks)

Run `pytest --cov=src --cov-report=term-missing`. Record the number. Then, for at least
three mutants (change `<=` to `<`, `min` to `max`, `50` to `500`), state whether your suite
detects each one. If a mutant survives, add the test that kills it and re-run.

## Expected results

| Measurement | Expected |
|---|---|
| Tests written | ≥ 12, at least 4 failure-path |
| Boundary for the cap | `days = 100` at 50/day with 5000 cap |
| Failing test before fix | exactly one, with a clear message |
| Coverage on the module | ≥ 95 % (it is a small module; lower is suspicious) |
| Surviving mutants | 0 after Task 5 |

## Testing instructions

```bash
pytest -q
pytest --cov=src --cov-report=term-missing
```

**Do not** chase 100 % coverage. If a line is unreachable, delete it or mark it with a
comment explaining why; a coverage exclusion is a claim that must be justified.

## Deliverables

- `src/library/fines.py`
- `tests/test_fines.py`, `tests/test_loan_service.py`
- `test-report.md`: partition table, boundary arithmetic, the defect explanation, coverage
  numbers, and the mutation table (mutant → detected? → test that kills it).

## Assessment criteria

| Criterion | Marks |
|---|---|
| Partition and boundary derivation correct, with arithmetic shown | 2 |
| Tests are meaningful and parametrised sensibly | 2 |
| Defect found, explained, fixed, and guarded by a regression test | 2 |
| Fake vs mock used deliberately and justified | 2 |
| Coverage and mutation results interpreted, not just quoted | 2 |

## Extension activities

1. Add a `date`-based cap (e.g. fines stop accruing after 60 days) and show which existing
   tests now fail — that is a specification change, not a bug.
2. Introduce a deliberately wrong implementation and measure how many of your tests fail.
   Fewer than three failures means your suite is weak.
3. Convert the suite to property-based testing with `hypothesis` for the invariant
   `0 <= fine(due, returned) <= replacement_value`.
