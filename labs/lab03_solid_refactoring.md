# Lab 03 — Refactoring to SOLID

**Module:** 03 · **Time:** 3 hours · **Weight:** 10 marks

## Objectives

1. Recognise each SOLID violation in real code and name the smell.
2. Refactor in small, behaviour-preserving steps with tests as the safety net.
3. Explain the cost of each refactoring, not only its benefit.
4. Apply dependency injection to make a rule testable without I/O.

## Background

The class below "works" and is deployed. It is also the reason every change takes a week.

```python
import smtplib
import sqlite3
from decimal import Decimal


class OrderProcessor:
    def process(self, order: dict) -> dict:
        # 1. validate
        if not order.get("items"):
            raise ValueError("empty order")
        # 2. price, with discount rules inline
        total = Decimal(0)
        for item in order["items"]:
            total += Decimal(item["price"]) * item["qty"]
        if order.get("customer_type") == "student":
            total = total * Decimal("0.90")
        elif order.get("customer_type") == "staff":
            total = total * Decimal("0.80")
        # 3. persist
        conn = sqlite3.connect("orders.db")
        conn.execute("INSERT INTO orders VALUES (?, ?)", (order["id"], str(total)))
        conn.commit()
        # 4. notify
        server = smtplib.SMTP("localhost")
        server.sendmail("shop@example.edu", order["email"], f"Total {total}")
        # 5. report
        with open("report.csv", "a") as f:
            f.write(f"{order['id']},{total}\n")
        return {"id": order["id"], "total": str(total)}
```

## Required tools

- Python 3.10+, `pytest`.
- Notebook `SE03_SOLID_Principles.ipynb`.

## Tasks

### Task 1 — Characterise before changing (1 mark)

List **five** distinct responsibilities in `OrderProcessor`, each with the *actor* who would
request a change to it (SRP). Then write three characterisation tests that pin the current
behaviour (including the discount arithmetic) **before** you modify anything.

### Task 2 — Extract pricing (2 marks)

Move pricing into a `PricingPolicy` abstraction with a `StudentPricing` and `StaffPricing`
implementation. New customer types must be added without editing existing code (OCP).

**Acceptance:** adding `AlumniPricing` requires no change to `OrderProcessor`.

### Task 3 — Invert the dependencies (2 marks)

Introduce ports for persistence and notification, and inject them. `OrderProcessor` must
not import `sqlite3` or `smtplib`. Provide in-memory implementations for tests.

**Acceptance:** a test constructs `OrderProcessor(InMemoryOrders(), RecordingNotifier())`
and asserts on the recorded notification, with no database file created.

### Task 4 — Segregate the notifier interface (1 mark)

Your notifier port probably has one method. Now suppose orders must also produce a CSV row
and a warehouse pick list. Show how a single fat `OutputPort` with three methods violates
ISP, then split it. Explain what a test double had to implement before and after.

### Task 5 — Liskov check (2 marks)

Write a function `apply_discount(policy: PricingPolicy, total: Decimal) -> Decimal` that is
documented to never return more than `total`. Implement a `FreeShippingPricing` that
violates that postcondition, show the failure, then fix it — either by narrowing the
contract or by changing the type. State which you chose and why.

### Task 6 — Report the refactoring (2 marks)

For each of the five SOLID principles, state: the smell found, the change made, the cost
(more files? more indirection? wiring?), and one thing that is now *harder*.

## Expected results

| Check | Expected |
|---|---|
| Characterisation tests written first | 3 tests passing against the original class |
| Student order of 100.00 | 90.00 |
| Staff order of 100.00 | 80.00 |
| New pricing type added | no edit to `OrderProcessor` |
| Processor unit tests | run without files, database or network |
| LSP violation | demonstrated as a failing test, then fixed |

## Testing instructions

```bash
pytest -q tests/            # all green before and after each refactoring step
pytest --cov=src --cov-report=term-missing
```

Refactor in commits of one principle each, tests green at every step. A single large commit
that "applies SOLID" cannot be reviewed and will not earn the marks for Task 6.

## Deliverables

- `src/` with the refactored design.
- `tests/` including the three characterisation tests.
- `refactoring-log.md`: smell → change → cost, one entry per principle, plus the LSP
  decision.

## Assessment criteria

| Criterion | Marks |
|---|---|
| Characterisation tests precede changes | 1 |
| Pricing is open for extension | 2 |
| Dependencies inverted; processor has no I/O imports | 2 |
| ISP split justified by a concrete test-double cost | 1 |
| LSP violation demonstrated and fixed coherently | 2 |
| Costs (not just benefits) reported for each principle | 2 |

## Extension activities

1. Add a `TaxPolicy` and a `Rounding` policy; show how many constructor arguments
   `OrderProcessor` now needs, then introduce a small configuration object.
2. Measure the change: count files, lines, and the number of tests needed for the same
   confidence, before and after.
3. Argue the opposite case: for which *future* change would the original 40-line class have
   been cheaper? Be specific.
