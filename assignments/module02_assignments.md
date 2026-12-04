# Module 02 — Assignments

---

## Assignment 2.1 — Banking Domain Model (basic)

**Time:** 3 hours · **CLO2** · **Deliverable:** `a21_bank/` + `a21_notes.md`

### Scenario

Model a small retail bank: customers own accounts; accounts are current or savings; transfers move
money between accounts; overdrafts are forbidden on savings; every movement is recorded.

### Tasks

1. **Classes (3 marks).** Implement `Customer`, `Account`, `SavingsAccount`, `CurrentAccount`,
   `Transaction` with invariants enforced in the classes. Use `Decimal` for money.
2. **Inheritance decision (2 marks).** Decide whether `SavingsAccount` should inherit from
   `Account`. Justify with the Liskov test and show one behaviour that differs.
3. **Transfer (3 marks).** Implement `transfer(src, dst, amount)` that is atomic from the caller's
   view: either both accounts change or neither. Raise clear exceptions for insufficient funds and
   currency mismatch. (In-memory is fine; do not use a database.)
4. **Tests (2 marks).** ≥ 8 tests including: overdraft on savings, zero/negative amount, transfer
   that would overdraw, and a successful transfer preserving the total.

### Rubric

| Criterion | Marks | Full marks |
|---|---|---|
| Classes with enforced invariants | 3 | no invalid state reachable through the public API |
| Inheritance decision | 2 | Liskov reasoning; a concrete differing behaviour |
| Transfer atomicity | 3 | no partial state on any failure path |
| Tests | 2 | failure paths covered, total-preservation asserted |

### Extension

Add transaction reversal with an audit trail, and explain why reversal is not simply a negative
transaction in this domain (or argue that it is).

---

## Assignment 2.2 — Refactor a Procedural Script to Objects (intermediate)

**Time:** 4–5 hours · **CLO2** · **Deliverable:** `a22/` + `a22_report.md`

### Scenario

The script below is used to generate weekly attendance reports. It works; it is 120 lines of
top-level code with global state.

```python
records = []
def load(path):
    global records
    for line in open(path):
        student, course, present = line.strip().split(",")
        records.append({"student": student, "course": course, "present": present == "Y"})

def report():
    out = {}
    for r in records:
        key = (r["student"], r["course"])
        out.setdefault(key, [0, 0])
        out[key][0] += 1
        out[key][1] += 1 if r["present"] else 0
    for (s, c), (total, present) in sorted(out.items()):
        print(f"{s},{c},{present}/{total},{100 * present / total:.0f}%")
```

### Tasks

1. **Characterise (2 marks).** Write at least 4 tests against the *current* behaviour before
   changing anything. Include a case with a malformed line.
2. **Refactor (3 marks).** Produce an object design: a record type, a loader, an aggregator, a
   formatter. No global state; dependencies passed in. Keep the output identical for valid input.
3. **Handle errors (2 marks).** Decide and document the behaviour for a malformed line (skip and
   count? fail?). Implement it and test it.
4. **Report (3 marks).** Before/after: lines of code, number of tests, how many files a new report
   format would touch, and one thing that got *worse*.

### Rubric

| Criterion | Marks | Full marks |
|---|---|---|
| Characterisation tests first | 2 | they fail if behaviour changes, including the malformed case |
| Refactoring to objects | 3 | no globals; single responsibility per class; identical valid output |
| Error handling decision | 2 | documented, implemented, tested, justified |
| Report | 3 | quantitative comparison and an honest downside |

### Extension

Add a second output format (JSON) and measure how many files changed versus the original script.

---

## Marking notes (instructor)

- Reject submissions that use `float` for money in 2.1 (maximum 6/10 overall) unless the student
  explicitly justifies it — the course rule is `Decimal`.
- In 2.2, a "refactor" that rewrites from scratch without characterisation tests is capped at 5/10:
  the point is safe change, not a new program.
