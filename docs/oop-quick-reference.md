# OOP Quick Reference

## 1. The four mechanisms

| Mechanism | Definition | Python form |
|---|---|---|
| Encapsulation | Bundling state with the operations that keep it valid | class + methods; `_private` convention |
| Abstraction | Exposing *what*, hiding *how* | methods, properties, protocols/ABCs |
| Inheritance | Reusing a general type's contract | `class B(A)` |
| Polymorphism | One call, several behaviours | overriding, duck typing, `Protocol` |

**Encapsulation is not "make attributes private".** It is the guarantee that the object's
invariants hold at every boundary: if `balance` may never go negative, the only way to
change it is through a method that checks.

## 2. Class anatomy

```python
from dataclasses import dataclass, field


@dataclass(frozen=True)                     # value object: equal by value, immutable
class Money:
    amount: int                             # minor units: never float for money
    currency: str = "PKR"

    def __post_init__(self) -> None:
        if self.amount < 0:
            raise ValueError("amount must be non-negative")


@dataclass
class Account:                              # entity: equal by identity
    account_id: str
    balance: Money = field(default_factory=lambda: Money(0))

    def withdraw(self, amount: Money) -> None:
        if amount.currency != self.balance.currency:
            raise ValueError("currency mismatch")
        if amount.amount > self.balance.amount:
            raise ValueError("insufficient funds")
        self.balance = Money(self.balance.amount - amount.amount)
```

**Why `frozen=True`:** a value object that can change is a source of aliasing bugs
(two references, one mutation). Immutability makes it safe to share and hash.

## 3. Composition vs inheritance

| Question | Use |
|---|---|
| "is-a" and the subtype truly substitutes | inheritance |
| "has-a" or "uses-a" | composition |
| Behaviour varies along two axes | composition (two small objects) |

Inheritance couples you to the parent's *implementation*, not just its interface. Prefer
composition when in doubt; the Liskov rule (Module 03) is the test for whether inheritance
is legitimate.

## 4. Interfaces and abstract classes

```python
from abc import ABC, abstractmethod
from typing import Protocol


class Notifier(Protocol):                   # structural: no inheritance required
    def send(self, to: str, body: str) -> None: ...


class Repository(ABC):                      # nominal: explicit inheritance
    @abstractmethod
    def get(self, key: str) -> dict: ...
```

- `Protocol` → duck typing with type checking. Use for ports in hexagonal architecture.
- `ABC` → explicit contract with shared partial implementation. Use for template methods.
- Python has multiple inheritance; use it for mixins only, and keep MRO shallow.

## 5. Dunder methods worth knowing

| Method | Enables | Note |
|---|---|---|
| `__init__` | construction | do not do I/O here |
| `__repr__` | debugging output | should be unambiguous |
| `__eq__` + `__hash__` | value comparison, dict keys | must be defined together |
| `__lt__` | sorting | with `functools.total_ordering` |
| `__enter__`/`__exit__` | `with` blocks | use for resources |
| `__iter__` | `for` loops | return an iterator |
| `__len__` | `len()` | must be O(1) to be honest |
| `__call__` | callable objects | useful for strategies |

## 6. Coupling and cohesion

**Cohesion** — how strongly one class's responsibilities belong together. Aim high.
**Coupling** — how much one class depends on another's details. Aim low.

| Smell | Indicator | Fix |
|---|---|---|
| God class | > ~300 lines, many unrelated methods | split by responsibility |
| Feature envy | method uses another object's data more than its own | move the method |
| Shotgun surgery | one change touches many files | group what changes together |
| Divergent change | one class changes for unrelated reasons | split |
| LCOM high | methods sharing no fields | extract class |

Measure with a linter and by reading, not by a single number.

## 7. OO analysis and design in five steps

1. **Identify nouns** in the requirements → candidate classes (discard weak ones).
2. **Identify verbs** → responsibilities/methods on those classes.
3. **Assign state**: what must each object know to do its job, and nothing more?
4. **Define relationships**: association, aggregation, composition, inheritance — with
   multiplicity.
5. **Stress the model**: add a requirement that is plausible but new, and see how many
   classes change. If many, the boundaries are wrong.

## 8. Python-specific pitfalls

| Pitfall | Why it bites | Avoid |
|---|---|---|
| Mutable default argument | shared across calls | `field(default_factory=list)` |
| Class attribute mutation | shared by all instances | initialise in `__init__` |
| `is` vs `==` | identity vs equality | `==` unless comparing to `None` |
| Late binding in closures/loops | all lambdas see the last value | bind with a default argument |
| Deep inheritance chains | fragile base class | compose |
| `super()` in multiple inheritance | surprising MRO | prefer composition |

## 9. Checklist for a reviewable class

- [ ] One reason to change (SRP)
- [ ] Invariants enforced at construction and mutation
- [ ] No I/O in the constructor
- [ ] Dependencies passed in, not created inside
- [ ] Names are domain words, not abbreviations
- [ ] `__repr__` for debugging
- [ ] Equality semantics are intentional and documented
- [ ] Unit-testable without a database, network or clock
