# SOLID Principles Reference

For each principle: the rule, the smell that shows it is violated, the refactoring, and
the cost of applying it. **Every principle has a cost** — applying them everywhere
produces as many indirection layers as ignoring them produces rigidity.

## 1. Single Responsibility Principle (SRP)

> A class should have one reason to change — one *actor* whose needs it serves.

| | |
|---|---|
| Smell | A class that mentions HTTP, SQL and business rules; "and" in the class description |
| Refactor | Split by actor: `Invoice` (rules), `InvoiceRepository` (storage), `InvoicePdfRenderer` (presentation) |
| Test | Name the people who could request a change. More than one group → more than one responsibility |
| Cost | More classes, more wiring; over-splitting produces classes that are pure data holders |

**Careful:** SRP is about *actors*, not line count. A 500-line class with one reason to
change is fine; a 50-line class serving two departments is not.

## 2. Open/Closed Principle (OCP)

> Open for extension, closed for modification: add behaviour without editing tested code.

```python
# violated: every new discount edits this function
def discount(kind: str, total: int) -> int:
    if kind == "student": return total * 10 // 100
    if kind == "staff":   return total * 20 // 100
    return 0

# satisfied: new behaviour = new class
class Discount(Protocol):
    def apply(self, total: int) -> int: ...

class StudentDiscount:
    def apply(self, total: int) -> int: return total * 10 // 100
```

| | |
|---|---|
| Smell | growing `if/elif` chain on a type code; editing a switch for each new case |
| Refactor | strategy/factory registry keyed by type; plugin interface |
| Cost | indirection; you cannot be "closed" against a change in the *concept* — a new tax rule may need a new parameter everywhere |

**Reality check:** OCP is best applied to variation you have already observed twice. Guess
the third case wrong and you have built an abstraction for a requirement that never came.

## 3. Liskov Substitution Principle (LSP)

> A subtype must be usable wherever the supertype is, without the caller knowing.

Rules a subtype must not break:

1. **Preconditions** may not be strengthened.
2. **Postconditions** may not be weakened.
3. **Invariants** of the parent must hold.
4. No new exceptions the parent's contract does not allow.

```python
class Rectangle:
    def set_width(self, w): ...
    def set_height(self, h): ...

class Square(Rectangle):        # classic violation: independent set_w/set_h cannot hold
    ...
```

| | |
|---|---|
| Smell | `if isinstance(x, Sub)` in the caller; a subclass that raises `NotImplementedError` for an inherited method |
| Refactor | make `Square` a separate type, or make the base immutable (`set_size`) |
| Cost | sometimes the domain genuinely has no substitutable hierarchy — the answer is composition, not more inheritance |

## 4. Interface Segregation Principle (ISP)

> Clients should not depend on methods they do not use.

| | |
|---|---|
| Smell | a `Repository` with 20 methods, of which a read-only report uses 2; mocks implementing 20 stubs |
| Refactor | split by client: `Reader`, `Writer`, `BulkLoader` |
| Cost | more small interfaces; risk of fragmenting a cohesive contract |

ISP is about **compile-time/test-time coupling**: in Python the cost shows up as mocks
that must stub irrelevant methods.

## 5. Dependency Inversion Principle (DIP)

> Depend on abstractions, not on concretions. High-level policy must not import low-level
> detail.

```python
# violated: policy chooses its own database
class EnrolmentService:
    def __init__(self) -> None:
        self.repo = PostgresEnrolmentRepository("postgresql://...")

# satisfied: the port is owned by the policy layer
class EnrolmentRepository(Protocol):
    def enrol(self, student_id: str, section_id: str) -> str: ...

class EnrolmentService:
    def __init__(self, repo: EnrolmentRepository) -> None:
        self.repo = repo
```

Notice **who owns the interface**: the policy owns the port; the database adapter
implements it. That inversion is what makes the domain testable in microseconds and lets
you swap storage without touching rules.

| | |
|---|---|
| Smell | `import psycopg` / `import requests` inside a business class |
| Refactor | constructor injection + a port; wire in a composition root |
| Cost | one more layer; for a 200-line script it is pure overhead |

## 6. Supporting principles

| Principle | Meaning | Failure mode when overdone |
|---|---|---|
| DRY | one authoritative representation of each piece of knowledge | premature deduplication of things that merely look alike |
| KISS | simplest thing that satisfies the requirement | "simple" that ignores a real constraint |
| YAGNI | do not build for needs you do not have | refusing a cheap, certain future requirement |
| Separation of concerns | different concerns in different modules | layers that only forward calls |

**DRY caveat:** duplicate *knowledge*, not *text*. Two identical-looking pieces of code
that change for different reasons should stay separate.

## 7. Clean code checklist

- [ ] Names are pronounceable domain words; no `data2`, `tmp`, `mgr`
- [ ] Functions do one thing at one level of abstraction; < ~20 lines is a useful signal
- [ ] No boolean parameters that switch behaviour — pass a strategy instead
- [ ] No comments explaining *what*; comments explain *why*
- [ ] No dead code (it is not free: it must be read, maintained and trusted)
- [ ] Errors are explicit; no `except Exception: pass`
- [ ] No magic numbers; named constants with a source
- [ ] Consistent formatting (one formatter in CI)

## 8. Applying SOLID in a code review

1. For each class, ask: *who would request a change here?*
2. Find `if/elif` on type codes → candidate OCP/Strategy.
3. Find subclass overrides that raise → LSP violation.
4. Find a class importing a driver/SDK → DIP violation.
5. Find interfaces where most methods are `pass` in tests → ISP violation.
6. Then stop. Do not refactor code you are not changing; SOLID is a tool for change,
   not a moral standard.
