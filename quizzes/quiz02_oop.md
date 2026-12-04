# Quiz 02 — OOP and Software Design

**Module 02 · 10 MCQs + 5 scenario questions · 20 minutes · Open book**

## Part A — Multiple choice

**1.** Encapsulation is best described as:
(a) making every attribute private (b) bundling state with the operations that keep it valid
(c) using getters and setters for everything (d) hiding a class in a module

**2.** A `Square` subclass of `Rectangle` that cannot independently set width and height is a
problem because: (a) it is slower (b) it violates substitutability, so callers break (c) Python
forbids it (d) it needs multiple inheritance

**3.** `class Car: engine = Engine()` (class attribute) causes:
(a) a syntax error (b) every car sharing one engine instance (c) lazy loading (d) nothing

**4.** Which relationship is composition?
(a) A student *has* a programme code (b) An order *owns* its line items, which die with it
(c) A course *has* a lecturer (d) An author *writes* many books

**5.** High cohesion means:
(a) a class has many small methods (b) a class's members work toward one responsibility
(c) a module imports nothing (d) methods are short

**6.** Adding a parameter to a method that every caller must now pass is an example of:
(a) encapsulation (b) increased coupling through the interface (c) polymorphism (d) aggregation

**7.** Polymorphism in Python is most commonly achieved by:
(a) multiple inheritance only (b) overriding a method or satisfying a protocol (c) using `global`
(d) type hints

**8.** A dataclass with `frozen=True` is useful when:
(a) the object must be a singleton (b) values must not change after construction, so sharing is
safe (c) the class has no methods (d) you need inheritance

**9.** An abstract base class differs from a `Protocol` mainly in that:
(a) ABCs are faster (b) ABCs require explicit inheritance, protocols are structural (c) protocols
cannot have methods (d) ABCs cannot be instantiated at all

**10.** The clearest sign of a God class is:
(a) more than 200 lines (b) methods that touch unrelated data and serve different actors (c) many
imports (d) a long constructor

## Part B — Scenario questions

**B1.** A `Report` class connects to a database, computes totals, and formats HTML. Name the
responsibilities, the actor behind each, and the smallest split that improves testability.

**B2.** Your team wants a `PremiumStudent` subclass of `Student` that rejects enrolment when
fees are unpaid. Explain why this may violate LSP and give a composition-based alternative.

**B3.** A method signature is `def process(data, flag1=False, flag2=True, mode="fast")`. What
design problems does this suggest, and how would you refactor it?

**B4.** You must choose between an interface with one `save()` method and one with
`save()`, `delete()`, `find()`, `bulk_load()`, `migrate()`. Which do you choose for a read-only
reporting service, and why?

**B5.** A class's methods share no instance fields. What does that tell you, what metric
captures it, and what would you do about it?
