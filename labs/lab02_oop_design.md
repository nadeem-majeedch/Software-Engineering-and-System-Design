# Lab 02 — Object-Oriented Design of a Library System

**Module:** 02 · **Time:** 3 hours · **Weight:** 10 marks

## Objectives

1. Derive classes from a narrative and assign responsibilities deliberately.
2. Enforce invariants through encapsulation rather than validation at call sites.
3. Choose composition over inheritance where the relationship is not a true subtype.
4. Measure and improve cohesion; identify unnecessary coupling.

## Background

A small library lends books to members. Rules:

- A book has an ISBN, title and one or more copies.
- A member may borrow at most 3 books at once.
- A loan has a due date 14 days after borrowing; a late return incurs a fine of 0.50 per
  day, capped at the item's replacement value.
- A book copy may be lost; a lost copy cannot be borrowed and charges the replacement value.

## Required tools

- Python 3.10+, `pytest`.
- Notebook `SE02_OOP_and_Design_Principles.ipynb`.

## Starter code

```python
from dataclasses import dataclass, field
from datetime import date, timedelta


@dataclass(frozen=True)
class Book:
    isbn: str
    title: str
    replacement_value: int      # minor units


@dataclass
class Copy:
    copy_id: str
    book: Book
    lost: bool = False


@dataclass
class Loan:
    copy: Copy
    member_id: str
    borrowed_on: date
    due_on: date
```

## Tasks

### Task 1 — Model the member and the borrowing rule (2 marks)

Add a `Member` class that owns its loans and enforces the three-book limit *inside* the
class. The rule must not be checkable-and-forgettable by callers: `Member.borrow(copy, on)`
either succeeds or raises a clear exception.

**Acceptance:** `member.borrow(fourth_copy, on)` raises, and the member still has exactly
three loans.

### Task 2 — Fines with exact arithmetic (2 marks)

Implement `Loan.fine(as_of: date) -> Decimal`:

- 0 before or on the due date;
- 0.50 per whole day late;
- capped at the book's replacement value.

**Do not call `date.today()` inside the method** — pass the date in. Explain in one sentence
why this makes the method testable.

### Task 3 — Composition and inheritance (2 marks)

Add a `Reference` copy type that cannot be borrowed (it may only be read on site). Do this
**without** making `Reference` a subclass of `Copy` if that would break substitutability;
explain your choice in ≤ 100 words. If you do use inheritance, justify it with the Liskov
test.

### Task 4 — Invariants under mutation (2 marks)

Implement `Copy.mark_lost()` and `Member.borrow()`. Show that a lost copy can never be
borrowed, even if a caller ignores a return value. Write two tests proving it.

### Task 5 — Cohesion and coupling review (2 marks)

Compute or estimate LCOM for your `Member` class (state the method you used). Identify one
place where you could reduce coupling, make the change, and report what got simpler and what
got more complex.

## Expected results

| Check | Expected |
|---|---|
| Borrowing a fourth book | raises `BorrowLimitExceeded`; loan count stays 3 |
| Fine for 3 days late | `Decimal("1.50")` |
| Fine for a very late return | capped at `replacement_value` |
| Borrowing a lost copy | raises; copy remains lost |
| All tests | pass with `pytest -q` |

## Testing instructions

```bash
pytest -q tests/test_library.py
```

At minimum, test: the limit boundary (3 ok, 4 rejected), the fine boundary (due date, one
day late, cap), lost copies, and the reference-copy rule. **Boundary tests are where the
marks are** — a test at "10 days late" alone proves little.

## Deliverables

- `library/` package with `Book`, `Copy`, `Loan`, `Member`.
- `tests/test_library.py` with ≥ 10 tests, including 4 failure cases.
- `design-notes.md`: class responsibilities, the composition/inheritance decision, LCOM
  estimate, and one coupling improvement.

## Assessment criteria

| Criterion | Marks |
|---|---|
| Invariants enforced in the class, not at call sites | 2 |
| Exact money arithmetic and injected date | 2 |
| Composition/inheritance decision justified | 2 |
| Tests cover boundaries and failures | 2 |
| Cohesion/coupling analysis is concrete, not generic | 2 |

## Extension activities

1. Add reservations: a queue per book, with fair ordering when a copy returns.
2. Replace the borrowing limit constant with a policy object (preview of Strategy).
3. Add `__repr__` and `__eq__` where they make failures readable, and explain where
   equality by value is *wrong* for this domain.
