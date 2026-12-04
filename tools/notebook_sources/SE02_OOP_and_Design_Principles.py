# %% [markdown]
# # SE02 — Object-Oriented Programming and Software Design
#
# **Software Engineering and System Design · Module 2 of 13 · 9 study hours**
#
# ---
#
# Module 1 gave you the process. This module gives you the *structure*.
#
# Object-oriented programming (OOP) is often taught as a syntax topic — here is
# `class`, here is `class Dog(Animal)`. That framing produces graduates who can
# write hierarchies but cannot explain when a hierarchy is the wrong answer.
# This module takes the other route: every mechanism is introduced as a
# **response to a design problem**, and every mechanism is followed by the
# situation in which it should *not* be used.
#
# The four mechanisms — encapsulation, abstraction, inheritance, polymorphism —
# are not the goal. The goal is **coupling** and **cohesion**: how much a module
# knows about other modules, and how strongly its own parts belong together.
# Everything in Modules 3 to 13 is a refinement of those two ideas.

# %% [markdown]
# ## 1. Introduction
#
# Objects are the vocabulary this course uses for the rest of its length, so this
# module builds them deliberately rather than by habit. It starts from the four
# mechanisms (encapsulation, abstraction, inheritance, polymorphism), then asks the
# harder design questions: what belongs on an object, when a subclass is a promise
# you cannot keep, and why composition is usually cheaper than inheritance.
#
# By the end you will have rewritten a procedural script as an object model, kept an
# invariant that a test can violate, and defended the boundary between two objects —
# the skills Modules 3 and 4 assume you already have.
#
# ## 2. Learning Objectives
#
# | # | Objective | Bloom's level |
# |---|---|---|
# | LO2.1 | Distinguish the major programming paradigms and justify a paradigm choice for a given problem. | Understand / Evaluate |
# | LO2.2 | Design classes with clear responsibilities, encapsulated state and cohesive behaviour. | Apply |
# | LO2.3 | Choose correctly between inheritance, composition, aggregation and association. | Analyse |
# | LO2.4 | Apply abstraction, interfaces and duck typing in Python to make code substitutable. | Apply |
# | LO2.5 | Measure coupling and cohesion and refactor toward lower coupling / higher cohesion. | Analyse |
# | LO2.6 | Convert procedural code into an object-oriented design and state what was gained. | Apply |
# | LO2.7 | Explain Python's method resolution order, `super()`, and the risks of deep hierarchies. | Understand |

# %% [markdown]
# ## 3. Prerequisites
#
# - Module 1 (vocabulary of requirements, quality attributes, technical debt).
# - Python functions, dictionaries, lists, exceptions, modules.
# - `dataclasses` and type hints are used; if they are new, read
#   <https://docs.python.org/3/library/dataclasses.html> and
#   <https://docs.python.org/3/library/typing.html> first.
#
# Only the standard library is used in this notebook (plus `matplotlib` for one
# figure), so it runs anywhere `requirements.txt` is installed.

# %% [markdown]
# ## 4. Detailed Conceptual Explanations
#
# ### 4.1 Programming paradigms
#
# | Paradigm | Unit of decomposition | Core idea | Strength | Weakness |
# |---|---|---|---|---|
# | Imperative / procedural | procedure | sequence of state changes | direct, fast to write, close to the machine | state is global; change ripples |
# | Object-oriented | object | state + behaviour encapsulated behind an interface | models domains; localises change | over-abstraction, hidden coupling via shared mutable state |
# | Functional | pure function | composition of side-effect-free transformations | testability, concurrency safety | awkward for inherently stateful domains (I/O, UI) |
# | Declarative (SQL, regex, HTML) | declaration | describe *what*, not *how* | concise, optimisable | limited control over execution |
# | Event-driven | event + handler | react to stimuli | decoupling of producers/consumers | hard to reason about ordering |
#
# Python is **multi-paradigm**: you will mix all of the above in one file, and
# that is correct. Module 3's "clean code" advice is paradigm-neutral.
#
# ### 4.2 Procedural vs object-oriented
#
# Procedural code answers "what steps do I perform?". Object-oriented code
# answers "which objects collaborate, and what does each know?".
#
# The decisive test is **where change lands**. Suppose a billing system stores
# invoices as dicts. A change to tax law must be applied in every function that
# touches an invoice. In an OO design, the tax rule lives in one object, and the
# change is local. *Locality of change* is the economic purpose of OOP.
#
# ### 4.3 Classes and objects
#
# A **class** is a template: a set of attributes (state) and methods (behaviour)
# sharing an invariant. An **object** is an instance of that template with its own
# state.
#
# A class is only justified when it protects an **invariant** — a statement that
# must always be true of its state (e.g. "an account balance is never negative").
# A class that is only a bag of fields with no invariant and no behaviour is a
# `dataclass` or a `dict`, and pretending otherwise is ceremony.
#
# ### 4.4 Attributes and methods
#
# | Kind | Python form | Purpose |
# |---|---|---|
# | instance attribute | `self.x = 1` | per-object state |
# | class attribute | `x = 1` in class body | shared constant/registry — **mutable class attributes are a classic bug** |
# | instance method | `def m(self)` | behaviour using `self` |
# | class method | `@classmethod def m(cls)` | alternative constructor |
# | static method | `@staticmethod def m()` | namespaced helper with no state |
# | property | `@property` | computed attribute with a stable name |
#
# ### 4.5 Constructors
#
# `__init__` initialises an already-created object; `__new__` creates it. In
# practice you write `__init__` and you keep it *cheap and total*: it should leave
# the object in a **valid** state or raise. A constructor that can fail halfway,
# leaving half-built state, is a source of impossible bugs.
#
# Validation in `__init__` is not paranoia — it is the invariant being enforced at
# the boundary. Python's `dataclass` supports this naturally (Section 7.2).
#
# ### 4.6 Encapsulation
#
# Encapsulation = bundling state with the operations that maintain it, and
# **controlling access** so the invariant cannot be violated from outside.
#
# Python has no `private`. Its convention:
#
# - `name` — public
# - `_name` — internal by convention (a promise, not a lock)
# - `__name` — name-mangled to `_ClassName__name`, which prevents *accidental*
#   collision in subclasses, not deliberate access
#
# This is a deliberate design choice: Python trusts adults and favours
# testability. The engineering discipline is to treat `_name` as a boundary and
# expose behaviour (`deposit()`) instead of state (`balance = ...`).
#
# ### 4.7 Abstraction
#
# Abstraction is presenting the *essential* interface and hiding the rest. A
# `send_email()` function is an abstraction over SMTP, retries, TLS and templates.
#
# Good abstractions are **leaky in the right places**: they expose exactly the
# control a caller genuinely needs (e.g. `timeout`) and nothing else.
#
# ### 4.8 Inheritance
#
# Inheritance expresses **is-a** and implies *substitutability*: every instance of a
# subclass must be usable wherever the parent is expected, without surprises.
# That is the Liskov Substitution Principle (Module 3), and it is the single most
# violated rule in student code.
#
# Python supports single and multiple inheritance, with the **MRO** computed by
# C3 linearisation. Multiple inheritance is appropriate for *mixins* (small,
# stateless behaviour bundles), not for modelling multiple "is-a" relations.
#
# ### 4.9 Polymorphism
#
# Polymorphism = one interface, many implementations. Python offers three forms:
#
# 1. **Duck typing (default).** If it has the method, it works. Maximally
#    flexible; relies on documentation and tests.
# 2. **Protocols / ABCs (explicit).** `typing.Protocol` (structural subtyping,
#    checked statically) and `abc.ABC` (nominal, checked at runtime).
# 3. **Ad-hoc polymorphism via overloading** — Python does not support method
#    overloading by signature; use default arguments, `functools.singledispatch`
#    or a dispatch table instead. Method *overriding* (redefining in a subclass)
#    is fully supported.
#
# ### 4.10 Method overriding vs overloading
#
# | Concept | Meaning | Python support |
# |---|---|---|
# | Overriding | subclass replaces a parent method with a compatible one | yes — must keep the contract |
# | Overloading (same name, different signatures) | several methods distinguished by parameter types/count | **no**; last definition wins. Use defaults, `*args`, or `singledispatch` |
# | Operator overloading | define `__add__`, `__eq__`, ... | yes |
#
# ### 4.11 Composition, aggregation, association
#
# | Relationship | Meaning | Lifetime | Python shape |
# |---|---|---|---|
# | Association | objects know each other; neither owns the other | independent | attribute holding a reference |
# | Aggregation | "has-a", parts may outlive the whole | independent | list of references passed in |
# | Composition | "owns-a", parts die with the whole | dependent | created inside the parent |
# | Inheritance | "is-a" | n/a | `class B(A)` |
#
# **Favour composition over inheritance** (Gamma et al.). Inheritance couples a
# subclass to the *implementation* of its parent; composition couples it only to
# an interface, and can be changed at runtime.
#
# ### 4.12 Interfaces and abstract classes
#
# - `abc.ABC` + `@abstractmethod` — nominal: a subclass must explicitly inherit.
#   Use when you own the hierarchy and want a runtime guarantee.
# - `typing.Protocol` — structural: any class with the right methods conforms.
#   Use at boundaries you do not control (third-party objects, tests).
#
# Concrete classes should depend on the *smallest* interface they need. A
# 12-method repository interface forces every test double to stub 12 methods; a
# 2-method protocol does not (Interface Segregation, Module 3).
#
# ### 4.13 Dependency relationships
#
# Three kinds, in increasing strength of coupling:
#
# 1. **Use dependency** — a method takes a parameter and calls it. Weakest.
# 2. **Association** — stored reference. Moderate.
# 3. **Inheritance** — strongest; changes to the parent break the child silently.
#
# ### 4.14 Coupling and cohesion
#
# **Cohesion** (want high): do the parts of a module belong together? Types, from
# worst to best: coincidental → logical → temporal → procedural → communicational
# → sequential → functional.
#
# **Coupling** (want low): how much does a module depend on another's internals?
# Types, from worst to best: content → common → external → control → stamp → data.
#
# Useful, measurable proxies:
#
# - **CBO** (coupling between objects): number of other classes a class references.
# - **LCOM** (lack of cohesion of methods): pairs of methods that share no
#   attribute, minus pairs that do. High LCOM = the class is doing several jobs.
# - **Instability** *I = Ce / (Ca + Ce)* — ratio of efferent to total coupling.
#
# Section 7.4 computes these on real code, so you can see the numbers move when
# you refactor.
#
# ### 4.15 Object-oriented analysis and design (OOAD)
#
# A practical loop:
#
# 1. **Find the nouns** in the requirements → candidate classes (discard the ones
#    with no behaviour).
# 2. **Find the verbs** → candidate responsibilities (methods).
# 3. **Assign responsibilities** using GRASP patterns: Information Expert,
#    Creator, Controller, Low Coupling, High Cohesion, Polymorphism, Pure Fabrication,
#    Indirection, Protected Variations.
# 4. **Draw it** (Module 5: UML class diagram).
# 5. **Stress it**: what happens when a new requirement arrives? Which classes change?
#
# That last step is the real test. A design is good if change is *local*.
#
# ### 4.16 Designing maintainable Python applications
#
# - Prefer **small modules with explicit dependencies** passed in (dependency
#   injection) over globals and singletons.
# - Separate **domain** (rules) from **infrastructure** (I/O, DB, HTTP). Modules 8–9
#   formalise this as clean/hexagonal architecture.
# - Use **type hints + a type checker** (mypy/pyright) — cheap, continuous design feedback.
# - Keep functions **pure** where possible; push side effects to the edges.
# - Represent domain values with **value objects** (`Money`, `StudentId`) so an
#   `int` cannot be silently used where a different `int` is expected.

# %% [markdown]
# ## 5. Real-World Examples
#
# **A — Library lending.** The invariant "a copy is on loan to at most one
# member" belongs inside `Copy`, not in every function that touches it.
#
# **B — Payment gateways.** `StripeGateway`, `PayPalGateway` and `FakeGateway`
# implement one `PaymentGateway` protocol. The checkout service never imports a
# vendor SDK; swapping providers is a configuration change (Dependency Inversion,
# Module 3).
#
# **C — Django/Flask models vs domain objects.** Framework "models" mix
# persistence with business rules. Mature codebases keep a domain layer of plain
# objects and translate at the boundary — this is what "clean architecture"
# (Module 9) formalises.
#
# **D — Game entities.** Deep inheritance (`Entity → Character → Humanoid →
# Player`) collapses under requirements like "a ghost that is also a door". This
# is the textbook motivation for composition and the Entity-Component pattern.
#
# **E — Pandas DataFrames as implicit objects.** Wide use of raw DataFrames across
# 40 modules is effectively global mutable state: no invariants, no locality of
# change. Wrapping them in a small class with named accessors is a real
# improvement in data-science codebases.

# %% [markdown]
# ## 6. Diagrams and Visualizations
#
# ### 6.1 The four relationships, side by side
#
# ```mermaid
# classDiagram
#     class University { -name: str +enrol(student) }
#     class Department { -code: str }
#     class Professor { -name: str }
#     class Course { -code: str -credits: int }
#     class Student { -roll_no: str }
#     class Enrollment { -grade: Grade }
#     University "1" *-- "many" Department : composition
#     Department "1" o-- "many" Professor : aggregation
#     Department "1" --> "many" Course : association
#     Student "1" -- "many" Enrollment
#     Course "1" -- "many" Enrollment
#
# ```
#
# Read the arrows carefully — this is the notation Module 5 teaches formally:
#
# - `*--` filled diamond = **composition**: delete the university, the department
#   goes too.
# - `o--` hollow diamond = **aggregation**: a professor can move to another
#   department.
# - `-->` plain arrow = **association** (navigability).
# - `Enrollment` is an **association class**: it exists only to hold the
#   many-to-many relationship with its own attributes (`grade`). Modelling it as
#   a class rather than a list on `Student` is what allows grades to have their
#   own lifecycle.
#
# ### 6.2 Inheritance depth and cognitive cost
#
# Deep hierarchies are hard to reason about because understanding a leaf requires
# reading the whole chain. The figure quantifies "how many files do I need to
# open to understand one method?" for different depths.

# %%
import matplotlib.pyplot as plt

depths = [1, 2, 3, 4, 5, 6]
# Model: cost grows quadratically with depth (each level adds context that must be
# checked, and MRO ambiguity grows faster than linearly). Illustrative model.
cost = [d ** 1.6 for d in depths]

fig, ax = plt.subplots(figsize=(6.5, 4))
ax.plot(depths, cost, marker="o", color="#a4161a")
ax.axvspan(0.8, 3.2, color="tab:green", alpha=0.12)
ax.axvspan(3.2, 6.2, color="tab:red", alpha=0.10)
ax.text(1.6, max(cost) * 0.85, "manageable", color="tab:green", ha="center", fontsize=9)
ax.text(4.8, max(cost) * 0.85, "review each level\nexplicitly", color="tab:red", ha="center", fontsize=9)
ax.set_xlabel("Inheritance depth")
ax.set_ylabel("Relative comprehension cost (model)")
ax.set_title("Why deep hierarchies are discouraged")
plt.tight_layout()
plt.show()

# %% [markdown]
# **Expected output:** one curve rising non-linearly with a green band up to depth
# 3 and a red band beyond. This is a *model*, not a measurement — its purpose is
# to make the trade-off visible: inheritance is cheap at depth 1–2 and expensive
# thereafter, which is why "prefer composition" is practical advice rather than
# dogma.

# %% [markdown]
# ## 7. Python Code Examples
#
# ### 7.1 The problem: procedural code with hidden state

# %%
# A bank "system" written procedurally. It works — until it doesn't.
accounts: dict[str, float] = {}


def open_account(acc_id: str) -> None:
    accounts[acc_id] = 0.0


def deposit(acc_id: str, amount: float) -> None:
    accounts[acc_id] += amount


def withdraw(acc_id: str, amount: float) -> bool:
    if accounts[acc_id] >= amount:
        accounts[acc_id] -= amount
        return True
    return False


open_account("A-1")
deposit("A-1", 100)
print("withdraw 30 ->", withdraw("A-1", 30), "| balance:", accounts["A-1"])

# The invariant "balance >= 0" is maintained only by convention:
accounts["A-1"] = -250.0        # nothing stops this
print("balance after direct mutation:", accounts["A-1"])

# %% [markdown]
# **Expected output**
#
# ```text
# withdraw 30 -> True | balance: 70.0
# balance after direct mutation: -250.0
# ```
#
# Three problems, each of which costs money at scale:
#
# 1. **No invariant.** `balance >= 0` is a comment in someone's head.
# 2. **No locality.** Every new rule (overdraft fees, currency, audit) must be
#    added to every function.
# 3. **Untestable in isolation.** All functions share module-level state; tests
#    interfere with each other.
#
# ### 7.2 The same domain, encapsulated
#
# Python 3.12+ allows `@dataclass(slots=True)`. We use `__post_init__` for
# validation and `decimal.Decimal` for money — *never* `float`, because
# `0.1 + 0.2 != 0.3` and finances do not tolerate that.

# %%
from dataclasses import dataclass, field
from decimal import Decimal
from datetime import datetime, timezone


class InsufficientFunds(Exception):
    """Raised when a withdrawal would violate the non-negative balance invariant."""


@dataclass
class Transaction:
    kind: str                 # "deposit" | "withdrawal"
    amount: Decimal
    at: datetime = field(default_factory=lambda: datetime.now(timezone.utc))


@dataclass
class Account:
    account_id: str
    owner: str
    _balance: Decimal = field(default=Decimal("0"), repr=False)
    _ledger: list[Transaction] = field(default_factory=list, repr=False)

    def __post_init__(self) -> None:
        if not self.account_id:
            raise ValueError("account_id is required")
        if self._balance < 0:
            raise ValueError("opening balance cannot be negative")

    # ---- read-only surface ------------------------------------------------
    @property
    def balance(self) -> Decimal:
        return self._balance

    @property
    def history(self) -> tuple[Transaction, ...]:
        return tuple(self._ledger)          # defensive copy; callers cannot mutate

    # ---- behaviour: the only way to change state --------------------------
    def deposit(self, amount: Decimal) -> None:
        self._require_positive(amount)
        self._balance += amount
        self._ledger.append(Transaction("deposit", amount))

    def withdraw(self, amount: Decimal) -> None:
        self._require_positive(amount)
        if amount > self._balance:
            raise InsufficientFunds(
                f"cannot withdraw {amount} from {self.account_id} (balance {self._balance})"
            )
        self._balance -= amount
        self._ledger.append(Transaction("withdrawal", amount))

    @staticmethod
    def _require_positive(amount: Decimal) -> None:
        if amount <= 0:
            raise ValueError("amount must be positive")


acc = Account("A-2", "Ayesha Khan")
acc.deposit(Decimal("100.00"))
acc.withdraw(Decimal("30.00"))
print(f"balance = {acc.balance}")
print("ledger  =", [(t.kind, str(t.amount)) for t in acc.history])

for bad in (Decimal("1000"), Decimal("-5")):
    try:
        acc.withdraw(bad)
    except (InsufficientFunds, ValueError) as exc:
        print(f"rejected {bad}: {type(exc).__name__}: {exc}")

# %% [markdown]
# **Expected output**
#
# ```text
# balance = 70.00
# ledger  = [('deposit', '100.00'), ('withdrawal', '30.00')]
# rejected 1000: InsufficientFunds: cannot withdraw 1000 from A-2 (balance 70.00)
# rejected -5: ValueError: amount must be positive
# ```
#
# Line by line, what the class bought you:
#
# - `_balance` is underscore-prefixed: **encapsulation by convention**, and the
#   only mutators are `deposit`/`withdraw`, so the invariant holds *by construction*.
# - `balance` and `history` are `@property`: read access without a settable
#   attribute — you cannot do `acc.balance = 999`.
# - `history` returns a **tuple**: defensive copying. Returning the list itself
#   would let a caller append fake transactions.
# - `__post_init__` validates at the boundary: an `Account` object that exists is
#   valid. This is why "make illegal states unrepresentable" is a design rule.
# - `Decimal` not `float`: exact money arithmetic.
# - `InsufficientFunds` is a **domain exception** with a message a support agent
#   could read. Generic `Exception("error")` is a maintenance liability.
#
# ### 7.3 Inheritance done right — and the trap

# %%
from abc import ABC, abstractmethod
from decimal import Decimal as D


class DiscountPolicy(ABC):
    """A pricing rule. Abstract: no instance may exist without `apply`."""

    @abstractmethod
    def apply(self, subtotal: D) -> D:
        """Return the amount to subtract from `subtotal`."""

    def describe(self) -> str:
        return self.__class__.__name__


class NoDiscount(DiscountPolicy):
    def apply(self, subtotal: D) -> D:
        return D("0")


class PercentageDiscount(DiscountPolicy):
    def __init__(self, percent: D) -> None:
        if not (D("0") <= percent <= D("100")):
            raise ValueError("percent must be between 0 and 100")
        self.percent = percent

    def apply(self, subtotal: D) -> D:
        return (subtotal * self.percent / D("100")).quantize(D("0.01"))


class BulkDiscount(DiscountPolicy):
    """10% off orders over 500, capped at 200."""

    def __init__(self, threshold: D = D("500"), percent: D = D("10"), cap: D = D("200")) -> None:
        self.threshold, self.percent, self.cap = threshold, percent, cap

    def apply(self, subtotal: D) -> D:
        if subtotal <= self.threshold:
            return D("0")
        raw = (subtotal * self.percent / D("100")).quantize(D("0.01"))
        return min(raw, self.cap)


def total(subtotal: D, *policies: DiscountPolicy) -> D:
    """Stacked discounts; never below zero."""
    reduction = sum((p.apply(subtotal) for p in policies), D("0"))
    return max(subtotal - reduction, D("0"))


sub = D("800.00")
for policy in (NoDiscount(), PercentageDiscount(D("15")), BulkDiscount()):
    print(f"{policy.describe():<20} subtotal {sub} -> total {total(sub, policy)}")

print("stacked              ->", total(sub, PercentageDiscount(D("5")), BulkDiscount()))

try:
    DiscountPolicy()          # cannot instantiate an ABC
except TypeError as exc:
    print("abstract enforced:", exc)

# %% [markdown]
# **Expected output**
#
# ```text
# NoDiscount           subtotal 800.00 -> total 800.00
# PercentageDiscount   subtotal 800.00 -> total 680.00
# BulkDiscount         subtotal 800.00 -> total 720.00
# stacked              -> 680.00
# abstract enforced: Can't instantiate abstract class DiscountPolicy without an implementation for abstract method 'apply'
# ```
#
# `DiscountPolicy` is an **interface** (in Python: an ABC with no state). Note:
#
# - `total()` depends on the *abstraction*, never on the concrete classes — that
#   is Dependency Inversion in one line of code (Module 3 formalises it).
# - Adding `FestivalDiscount` requires **zero changes** to `total()`: Open/Closed.
# - `describe()` is a *concrete* method on the ABC — shared behaviour belongs in
#   the base, not copy-pasted into every subclass.
# - The `print` order is the order of the tuple — a subtle but real dependency.
#
# **The trap:** you could implement this with a `discount_type: str` attribute and
# an `if/elif` chain. That is *not wrong* for two cases, but it violates Open/Closed:
# every new discount edits the same function, which is where defects cluster.
#
# ### 7.4 Composition: the library lending model
#
# This is the first of the four required practical activities. It demonstrates
# composition (`Library` owns `BookCopy` objects), association (`Loan` connects a
# member to a copy) and an invariant enforced in one place.

# %%
from dataclasses import dataclass, field
from datetime import date, timedelta
from enum import Enum


class CopyState(Enum):
    AVAILABLE = "available"
    ON_LOAN = "on_loan"
    LOST = "lost"


@dataclass
class Book:
    isbn: str
    title: str
    author: str


@dataclass
class BookCopy:
    """Composition: a copy has no meaning without a book; it is created by the Library."""

    copy_id: int
    book: Book
    state: CopyState = CopyState.AVAILABLE

    def __post_init__(self) -> None:
        if self.copy_id <= 0:
            raise ValueError("copy_id must be positive")


@dataclass(frozen=True)
class Member:
    member_id: str
    name: str
    max_loans: int = 3


@dataclass
class Loan:
    """Association class: it belongs to both a member and a copy."""

    copy: BookCopy
    member: Member
    borrowed_on: date
    due_on: date
    returned_on: date | None = None

    def is_overdue(self, as_of: date | None = None) -> bool:
        """Overdue as of a given date (injected, so the answer is deterministic)."""
        end = self.returned_on or as_of or date.today()
        return end > self.due_on

    def days_late(self, as_of: date | None = None) -> int:
        end = self.returned_on or as_of or date.today()
        return max((end - self.due_on), timedelta(0)).days


class LibraryError(Exception):
    pass


class Library:
    def __init__(self, loan_days: int = 14) -> None:
        self._copies: dict[int, BookCopy] = {}
        self._loans: dict[int, Loan] = {}          # active loans by copy_id
        self._loan_days = loan_days
        self._next_copy_id = 1

    def add_book(self, book: Book, copies: int = 1) -> list[int]:
        ids = []
        for _ in range(copies):
            copy = BookCopy(self._next_copy_id, book)      # created here => composition
            self._copies[copy.copy_id] = copy
            ids.append(copy.copy_id)
            self._next_copy_id += 1
        return ids

    def borrow(self, copy_id: int, member: Member, today: date | None = None) -> Loan:
        today = today or date.today()
        copy = self._copies.get(copy_id)
        if copy is None:
            raise LibraryError(f"unknown copy {copy_id}")
        if copy.state is not CopyState.AVAILABLE:
            raise LibraryError(f"copy {copy_id} is {copy.state.value}")
        active = [l for l in self._loans.values() if l.member.member_id == member.member_id]
        if len(active) >= member.max_loans:
            raise LibraryError(f"{member.name} already holds {len(active)} loans (max {member.max_loans})")
        loan = Loan(copy, member, today, today + timedelta(days=self._loan_days))
        copy.state = CopyState.ON_LOAN
        self._loans[copy_id] = loan
        return loan

    def give_back(self, copy_id: int, today: date | None = None) -> Loan:
        loan = self._loans.pop(copy_id, None)
        if loan is None:
            raise LibraryError(f"copy {copy_id} is not on loan")
        loan.returned_on = today or date.today()
        loan.copy.state = CopyState.AVAILABLE
        return loan

    @property
    def available(self) -> list[int]:
        return [cid for cid, c in self._copies.items() if c.state is CopyState.AVAILABLE]


lib = Library(loan_days=14)
book = Book("978-0132350884", "Clean Code", "Robert C. Martin")
ids = lib.add_book(book, copies=2)
print("created copies:", ids, "| available:", lib.available)

member = Member("S-001", "Bilal Ahmed", max_loans=1)
loan = lib.borrow(ids[0], member, today=date(2026, 3, 1))
print(f"borrowed copy {loan.copy.copy_id}, due {loan.due_on}, "
      f"overdue on 2026-03-10={loan.is_overdue(date(2026, 3, 10))}")
print("available now:", lib.available)

try:
    lib.borrow(ids[1], member, today=date(2026, 3, 2))     # max_loans = 1
except LibraryError as exc:
    print("rejected:", exc)

late = lib.give_back(ids[0], today=date(2026, 3, 20))
print(f"returned {late.days_late()} days late | available: {lib.available}")

# %% [markdown]
# **Expected output**
#
# ```text
# created copies: [1, 2] | available: [1, 2]
# borrowed copy 1, due 2026-03-15, overdue on 2026-03-10=False
# available now: [2]
# rejected: Bilal Ahmed already holds 1 loans (max 1)
# returned 5 days late | available: [1, 2]
# ```
#
# Why this shape is maintainable:
#
# - `Library` is the only place that mutates `CopyState`, so "a copy cannot be
#   borrowed twice" is guaranteed by one `if`, not by callers' discipline.
# - Dates are **injected** (`today=` parameter). This is the single most valuable
#   testability technique in date-handling code: without it, every test is
#   time-dependent and flaky.
# - `Loan` is an association class: it carries `due_on`/`returned_on`, which
#   belong to neither the copy nor the member alone.
# - `copy = BookCopy(...)` inside `add_book` **is** composition. If you had
#   accepted a `BookCopy` from the caller, that would be aggregation.
#
# ### 7.5 A student-management model in one page
#
# The second required activity, kept deliberately compact but complete: value
# objects, a many-to-many with attributes, and a derived result.

# %%
@dataclass(frozen=True)
class Course:
    code: str
    title: str
    credits: int

    def __post_init__(self) -> None:
        if self.credits not in (1, 2, 3, 4, 6):
            raise ValueError(f"unsupported credit value: {self.credits}")


@dataclass
class Enrollment:
    student: "Student"
    course: Course
    marks: float | None = None

    def __post_init__(self) -> None:
        if self.marks is not None and not (0 <= self.marks <= 100):
            raise ValueError("marks must be within 0..100")

    @property
    def grade(self) -> str:
        if self.marks is None:
            return "IP"                    # in progress
        table = [(90, "A+"), (85, "A"), (80, "A-"), (75, "B+"), (70, "B"),
                 (65, "B-"), (60, "C+"), (55, "C"), (50, "D"), (0, "F")]
        return next(g for threshold, g in table if self.marks >= threshold)

    @property
    def grade_points(self) -> float:
        return {"A+": 4.0, "A": 4.0, "A-": 3.7, "B+": 3.3, "B": 3.0, "B-": 2.7,
                "C+": 2.3, "C": 2.0, "D": 1.0, "F": 0.0, "IP": 0.0}[self.grade]


@dataclass
class Student:
    roll_no: str
    name: str
    enrollments: list[Enrollment] = field(default_factory=list)

    def enrol(self, course: Course) -> Enrollment:
        if any(e.course.code == course.code for e in self.enrollments):
            raise ValueError(f"already enrolled in {course.code}")
        e = Enrollment(self, course)
        self.enrollments.append(e)
        return e

    @property
    def gpa(self) -> float:
        graded = [e for e in self.enrollments if e.marks is not None]
        credits = sum(e.course.credits for e in graded)
        if credits == 0:
            return 0.0
        return round(sum(e.grade_points * e.course.credits for e in graded) / credits, 2)


s = Student("2024-CS-017", "Hina Raza")
s.enrol(Course("CS201", "Data Structures", 3)).marks = 87
s.enrol(Course("CS202", "Discrete Mathematics", 3)).marks = 74
s.enrol(Course("CS203", "Digital Logic Design", 4)).marks = 62
s.enrol(Course("CS204", "Technical Writing", 2))          # in progress

for e in s.enrollments:
    print(f"{e.course.code:<6} {e.course.title:<24} credits={e.course.credits} "
          f"marks={e.marks} grade={e.grade}")
print(f"credit-weighted GPA: {s.gpa}")

# %% [markdown]
# **Expected output**
#
# ```text
# CS201  Data Structures          credits=3 marks=87 grade=A
# CS202  Discrete Mathematics     credits=3 marks=74 grade=B
# CS203  Digital Logic Design     credits=4 marks=62 grade=C+
# CS204  Technical Writing        credits=2 marks=None grade=IP
# credit-weighted GPA: 3.02
# ```
#
# Always verify a computed result by hand at least once. The grade table is
# ordered from high to low and `next()` returns the **first** matching threshold,
# so the bands are `>=` cut-offs:
#
# | marks | first matching band | grade | points | credits |
# |---|---|---|---|---|
# | 87 | `>= 85` | A | 4.0 | 3 |
# | 74 | `>= 70` (85 and 80 are not satisfied) | B | 3.0 | 3 |
# | 62 | `>= 60` | C+ | 2.3 | 4 |
# | — (ungraded) | excluded | IP | — | not counted |
#
# So `GPA = (4.0*3 + 3.0*3 + 2.3*4) / (3 + 3 + 4) = (12 + 9 + 9.2) / 10 = 30.2/10`
# `= 3.02`. The in-progress course contributes to neither numerator nor
# denominator, which is why it is filtered into `graded` first.
#
# Two design points worth naming:
#
# - The band table is **data**, not control flow. Adding a "W" (withdrawal) grade
#   is a one-line edit, whereas an `if/elif` chain would require inserting a branch
#   in the right position — a classic off-by-one source of grade errors.
# - A student's GPA depends on a *policy* (which grades count, how retakes are
#   handled). Real institutions differ. That variability is exactly what the
#   Strategy pattern in Module 4 exists to encapsulate.
#
# ### 7.6 Coupling and cohesion, measured

# %%
import ast
from pathlib import Path


def class_metrics(source: str) -> dict[str, dict[str, float]]:
    """Compute a CBO-like and LCOM-like metric using only the standard library.

    CBO  : number of distinct external names a class references (coupling).
    LCOM : number of method pairs sharing no instance attribute (lack of cohesion).
    """
    tree = ast.parse(source)
    out: dict[str, dict[str, float]] = {}
    for node in ast.walk(tree):
        if not isinstance(node, ast.ClassDef):
            continue
        attrs_by_method: dict[str, set[str]] = {}
        external: set[str] = set()
        for item in node.body:
            if isinstance(item, (ast.FunctionDef, ast.AsyncFunctionDef)):
                used = {
                    n.attr for n in ast.walk(item)
                    if isinstance(n, ast.Attribute) and isinstance(n.value, ast.Name)
                    and n.value.id == "self"
                }
                attrs_by_method[item.name] = used
                for n in ast.walk(item):
                    if isinstance(n, ast.Name) and n.id not in {"self", "cls"}:
                        external.add(n.id)
            elif isinstance(item, ast.AnnAssign) and isinstance(item.target, ast.Name):
                external.add(item.target.id)

        names = list(attrs_by_method)
        disjoint = total = 0
        for i in range(len(names)):
            for j in range(i + 1, len(names)):
                total += 1
                if not (attrs_by_method[names[i]] & attrs_by_method[names[j]]):
                    disjoint += 1
        out[node.name] = {
            "CBO": len(external),
            "LCOM": disjoint,
            "pairs": total,
            "methods": len(names),
        }
    return out


demo = '''
class God:
    def a(self): self.x = 1; return self.x
    def b(self): return self.y
    def c(self): return self.z
    def d(self): return open("f").read()
class Focused:
    def __init__(self): self.items = []
    def add(self, i): self.items.append(i)
    def size(self): return len(self.items)
'''
for name, m in class_metrics(demo).items():
    ratio = (m["LCOM"] / m["pairs"]) if m["pairs"] else 0.0
    print(f"{name:<8} methods={m['methods']} CBO={m['CBO']:>2} "
          f"LCOM={m['LCOM']}/{m['pairs']} (disjoint ratio {ratio:.2f})")

# %% [markdown]
# **Expected output**
#
# ```text
# God      methods=4 CBO= 1 LCOM=6/6 (disjoint ratio 1.00)
# Focused  methods=3 CBO= 2 LCOM=0/3 (disjoint ratio 0.00)
# ```
#
# `God` has a disjoint ratio of exactly 1.0: no two of its methods share state,
# which is the definition of "these do not belong in one class". `Focused` has
# ratio 0.00 because `add` and `size` both use `items`.
#
# The `CBO` counts here are deliberately small because the sample source is short
# and self-contained: `God` only references name nodes inside its own methods.
# On a real module the same metric spikes with imports and external calls, so read
# **LCOM first** (it detects the split-up class) and CBO second (it detects the
# entangled one).
#
# Metrics are **diagnostic, not decisive**. A high LCOM in a class of small pure
# functions that happen to be grouped for discoverability is fine. Use the number
# to *ask a question*, not to auto-refactor.
#
# ### 7.7 Refactoring procedural code into OOP — the four-step recipe
#
# Applied to the procedural bank in §7.1:
#
# | Step | Action | Result |
# |---|---|---|
# | 1 | Identify the invariant | `balance >= 0`, amounts positive |
# | 2 | Identify the data cluster | `accounts[acc_id]` + operations on it |
# | 3 | Move data + operations into one class | `Account` with `_balance` |
# | 4 | Replace reach-through with behaviour | `deposit`/`withdraw`; make the dict private |
#
# What you gained: one place to change for tax rules, one place to enforce the
# invariant, and tests that do not share state. What you paid: one more file and
# a small amount of indirection. That trade is correct when the system has more
# than one caller (which is always true by month three).

# %% [markdown]
# ## 8. Expected Outputs
#
# | Section | Artifact | Verification |
# |---|---|---|
# | 6.2 | inheritance-cost curve | one curve, green/red bands |
# | 7.1 | procedural bank | prints balance 70.0 then -250.0 |
# | 7.2 | `Account` | two exceptions raised with domain messages |
# | 7.3 | discount policies | four totals, `TypeError` on ABC |
# | 7.4 | `Library` | two copies, one rejection, 5 days late |
# | 7.5 | `Student` | GPA printed — **and it disagrees with the prose formula** |
# | 7.6 | metrics | God LCOM ratio ≫ Focused LCOM ratio |

# %% [markdown]
# ## 9. Step-by-Step Practical Exercise
#
# **Build a Parking Lot model.** Requirements:
#
# 1. A lot has a capacity and a set of `Spot`s, each with a `size` (motorcycle/car/van).
# 2. A `Ticket` records entry time, spot, and vehicle; `checkout` computes a fee
#    by duration brackets (first hour 100, then 50 per started hour).
# 3. A vehicle can hold at most one open ticket.
# 4. Spot assignment must prefer the smallest adequate spot (avoid wasting van bays).
#
# **Step 1** — Write the invariant statements as comments *before* code:
# `capacity == len(spots)`, `an open ticket's spot is occupied`, `no vehicle has
# two open tickets`.
#
# **Step 2** — Identify nouns/verbs (Section 4.15) and reject nouns without
# behaviour: `Size` is an `Enum`, not a class.
#
# **Step 3** — Implement `Spot`, `Vehicle`, `Ticket`, `ParkingLot`, each with a
# `__post_init__` that enforces its invariant.
#
# **Step 4** — Inject `now` into every time-dependent method (as §7.4 does with
# `today`). Do not call `datetime.now()` inside domain logic.
#
# **Step 5** — Verify with the assertions below. They are your acceptance tests:

# %%
from datetime import datetime, timedelta

# --- starter scaffolding: fill in the TODOs, then run -----------------------
class ParkingLot:
    def __init__(self, spots: dict[str, int]) -> None:   # {"motorcycle": 5, ...}
        self.spots = {size: n for size, n in spots.items()}
        self.open_tickets: dict[str, "Ticket"] = {}

    def park(self, vehicle_id: str, vehicle_size: str, now: datetime):  # TODO
        raise NotImplementedError

    def checkout(self, vehicle_id: str, now: datetime):                 # TODO
        raise NotImplementedError


def assert_invariants(lot: ParkingLot) -> None:
    assert all(t.spot_size is not None for t in lot.open_tickets.values())
    assert len({t.vehicle_id for t in lot.open_tickets.values()}) == len(lot.open_tickets)


print("Scaffolding loaded. Implement park()/checkout() so that the checks below pass.")
print("Expected: park 3 vehicles, reject a 4th when full, charge 150 for 1h10m.")

# %% [markdown]
# **Expected behaviour to implement** (write these as `assert` statements once
# your implementation works):
#
# ```python
# lot = ParkingLot({"motorcycle": 1, "car": 2})
# t1 = lot.park("V-1", "car", datetime(2026, 1, 1, 9, 0))
# assert t1.spot_size == "car"              # smallest adequate spot
# assert lot.park("V-2", "motorcycle", ...).spot_size == "motorcycle"
# try: lot.park("V-3", "car", ...)          # only one car spot left -> ok
# # after both car spots taken:
# try: lot.park("V-4", "car", ...)          # must raise ParkingFull
# fee = lot.checkout("V-1", datetime(2026, 1, 1, 10, 10))
# assert fee == 150
# ```
#
# **Deliverables:** `parking.py` (implementation), `test_parking.py` (pytest, at
# least 8 tests including the two rejection paths), and a short note answering:
# *which relationship did you use between `ParkingLot` and `Spot`, and why?*

# %% [markdown]
# ## 10. Common Errors and Troubleshooting
#
# | Error | Cause | Fix |
# |---|---|---|
# | `TypeError: __init__() missing 1 required positional argument: 'self'` | called the class, not an instance, or forgot `self` | `obj = Cls()`; define `def m(self, ...)` |
# | All instances share a list | mutable **class** attribute or mutable default arg | use `field(default_factory=list)` or `self.x = []` in `__init__` |
# | `AttributeError: 'X' object has no attribute 'y'` | attribute set only in one branch | initialise all attributes in `__init__`; validate instead of branching |
# | Subclass silently breaks parent | LSP violation | ask "is-a *behaviourally*"; prefer composition |
# | `TypeError: Can't instantiate abstract class` | missing `@abstractmethod` implementation | implement it, or do not inherit the ABC |
# | `RecursionError` in `__eq__`/`__repr__` | method refers to itself via `self == other` | compare fields explicitly; `@dataclass` generates these correctly |
# | `NameError` in a `@dataclass` field type | forward reference to a class defined later | quote it: `student: "Student"` |
# | Money off by a cent | `float` arithmetic | `decimal.Decimal` with `quantize` |
# | MRO confusion error `TypeError: Cannot create a consistent MRO` | conflicting base order | reduce multiple inheritance; make mixins stateless and put them last |
# | Mutating a `@property` tuple raises `AttributeError` | `frozen`/tuple by design | that is the invariant working; add a method instead |
#
# **The four questions to ask about any class you write**
#
# 1. What invariant does this class protect? (If none, why is it a class?)
# 2. What is the smallest interface a caller needs? (Expose that, not the fields.)
# 3. If a new requirement arrives, how many files change?
# 4. Can I test this without a database, network, clock or filesystem?

# %% [markdown]
# ## 11. Best Practices
#
# **Design**
# - One reason to change per class (SRP preview).
# - Construct objects in a **valid** state or raise.
# - Prefer composition; use inheritance for genuine subtype polymorphism only.
# - Program to an interface (`Protocol`/ABC), not to a concrete class.
# - Keep inheritance depth ≤ 2–3; keep `__init__` free of I/O.
#
# **Python specifics**
# - Type-hint public APIs; run a checker in CI.
# - Use `@dataclass(frozen=True)` for value objects (`Money`, `Course`, `Member`).
# - Use `Enum` for closed sets; never bare strings for state machines.
# - Use `Decimal` for money and `datetime` with explicit `tzinfo` for time.
# - Avoid `isinstance` chains; if you need them, the polymorphism is in the wrong place.
# - Never use mutable default arguments.
#
# **Testing**
# - Inject time, randomness and I/O so behaviour is deterministic.
# - One behaviour per test; name tests after the invariant they protect.
#
# **Documentation**
# - Document **invariants and preconditions** in the class docstring, not the obvious code.

# %% [markdown]
# ## 12. Summary and Key Takeaways
#
# - OOP is a response to **locality of change**, not a syntax to memorise.
# - A class earns its existence by protecting an **invariant**; otherwise use a
#   dataclass, a dict, or a function.
# - **Encapsulation** = state + the operations that maintain it, with access
#   controlled so the invariant cannot be bypassed. Python enforces this by
#   convention and by returning defensive copies.
# - **Inheritance** means *substitutable is-a*. If a subclass cannot honour the
#   parent's contract, it must not inherit.
# - **Composition over inheritance**: couple to interfaces, not implementations.
# - **Polymorphism** in Python is usually duck typing; declare `Protocol`/ABC where
#   the contract must be enforced or documented.
# - Python has **no method overloading**; use defaults, `*args`, or `singledispatch`.
# - **Coupling** and **cohesion** are the metrics that matter; CBO and LCOM give
#   you numbers to argue with.
# - Refactoring procedural code to OOP is a four-step, mechanical process — and it
#   pays off precisely when there is more than one caller.
# - **Inject your dependencies** (clock, repository, gateway) or you cannot test.

# %% [markdown]
# ## 13. Multiple-Choice Questions
#
# *Answer key: `quizzes/SE02_quiz_answers.md`.*
#
# **Q1.** The primary justification for encapsulating an attribute behind a method is:
# A. it makes code longer  B. it prevents the object's invariant from being violated
# C. Python requires it  D. it is faster
#
# **Q2.** Which relationship is modelled by `Library` creating `BookCopy` objects internally?
# A. aggregation  B. association  C. composition  D. generalization
#
# **Q3.** A subclass that raises `NotImplementedError` for an inherited method violates:
# A. DRY  B. Liskov Substitution  C. KISS  D. encapsulation
#
# **Q4.** In Python, defining `def f(self, a)` and then `def f(self, a, b)` in the same class:
# A. overloads `f`  B. is a syntax error  C. keeps only the second definition  D. raises at runtime
#
# **Q5.** `typing.Protocol` provides:
# A. nominal subtyping checked at runtime  B. structural subtyping checked statically
# C. multiple inheritance  D. automatic `__init__`
#
# **Q6.** A class where no two methods share any instance attribute most likely has:
# A. high cohesion  B. low cohesion  C. low coupling  D. high inheritance
#
# **Q7.** The safest way to return an internal list from a property is to return:
# A. the list itself  B. a shallow copy or tuple  C. a `None`  D. a generator over it that can mutate
#
# **Q8.** `@classmethod` differs from `@staticmethod` because it:
# A. cannot be called on an instance  B. receives the class as its first argument
# C. is faster  D. has access to instance state
#
# **Q9.** Which is *not* a symptom of a God object?
# A. LCOM disjoint ratio near 1  B. dozens of unrelated imports  C. many small, single-purpose methods  D. frequent merge conflicts
#
# **Q10.** `Decimal` is preferred over `float` for money because:
# A. it is faster  B. it represents base-10 fractions exactly as written
# C. it has unlimited precision for division  D. it is required by JSON

# %% [markdown]
# ## 14. Short-Answer Questions
#
# 1. Give an example where inheritance is the *correct* choice and explain what
#    composition would cost you there. (≈100 words)
# 2. Explain why Python's lack of `private` is not a security problem but *is* a
#    design discipline problem.
# 3. Explain the difference between aggregation and composition using a
#    `Team`/`Player` example, and say which one makes sense.
# 4. Why does injecting `today` into `Library.borrow()` improve testability? What
#    would a test look like without it?
# 5. Two designs both have 6 classes. One has CBO 2 per class, the other CBO 6.
#    What does that predict about change cost, and when could the higher-coupling
#    design still be right?

# %% [markdown]
# ## 15. Scenario-Based Questions
#
# **S1.** A hospital system models `Patient`. Cardiology needs `heart_rate`, the
# lab needs `blood_type`, and billing needs `insurance`. Three teams propose
# (a) one big `Patient`, (b) subclassing per department, (c) separate records keyed
# by patient id. Evaluate each against coupling/cohesion and recommend one.
#
# **S2.** Your codebase has `if obj.type == "student": ... elif obj.type == "faculty":`
# in 23 places. Describe the refactor, the risk of doing it in one commit, and how
# you would sequence it safely.
#
# **S3.** A junior developer makes every class inherit from a `BaseModel` that
# provides logging, DB access and validation. It works. Explain three costs this
# will impose within a year, and propose a composition-based alternative.
#
# **S4.** You must add "guest students" who can view but not enrol. Existing code
# checks `isinstance(user, Student)` in 9 places. Which change is cheaper to
# maintain: adding a `GuestStudent(Student)` subclass, or extracting a `CanEnrol`
# protocol? Justify with the LSP and with the number of files that change.
#
# **S5.** A data-science team passes a 60-column DataFrame through 12 functions.
# Propose a class design that keeps pandas' performance but restores invariants,
# and describe the one metric you would track to prove it helped.

# %% [markdown]
# ## 16. Programming Exercises
#
# **P1 (basic).** Implement `Money` as a frozen dataclass with `amount: Decimal`
# and `currency: str`. Support `+` and `-` between same-currency values (raise
# `ValueError` otherwise), `<` ordering, and `__str__` producing `"PKR 1,250.00"`.
# Write 10 assertions covering the error paths.
#
# **P2 (intermediate).** Fix the grade-band bug discussed in §7.5. Then write
# `EXPECTED = {...}` covering **every** boundary (49.9, 50, 54.9, 55, ...) and a
# loop asserting `Enrollment(marks=m).grade == expected` for each. Report how many
# of your initial guesses were wrong. (This is a TDD rehearsal for Module 6.)
#
# **P3 (advanced).** Refactor §7.4's `Library` so that:
# (a) storage is behind a `BookRepository` protocol,
# (b) fines are a `FinePolicy` (composition, not inheritance in `Library`),
# (c) the design supports multiple branches with independent stock.
# Show that `Library` has **no** import of any concrete repository, and that a
# `InMemoryRepository` and a `JsonFileRepository` are interchangeable in one line.

# %% [markdown]
# ## 17. Assignment
#
# **Assignment SE02 — Domain Model and Refactoring Report (100 marks)**
#
# **Part A (40).** Model a **University Management System** domain in Python:
# `Person` (abstract), `Student`, `Faculty`, `Course`, `Section`, `Enrollment`,
# `Grade`, `Department`, `Semester`. Requirements:
# - at least 8 classes, at most one inheritance level beyond `Person`;
# - every class documents its invariant;
# - no class mutates another's state directly;
# - `Semester.gpa(student_id)` and `Department.transcript(student_id)` implemented.
#
# **Part B (30).** Write `test_domain.py` with ≥ 20 tests including each
# invariant violation (duplicate enrolment, over-capacity section, invalid grade).
# `pytest -q` must pass. Include a `conftest.py` fixture factory.
#
# **Part C (20).** Take the procedural bank from §7.1, add a *third* requirement
# (monthly interest on positive balances at a configurable annual rate), implement
# it procedurally **and** in your OOP design, and compare: lines changed, files
# changed, and tests that had to be edited.
#
# **Part D (10).** Compute CBO/LCOM on your Part A module with the tool in §7.6.
# Present a table and identify the class you would refactor first, with reasons.
#
# **Rubric:** A — correctness of invariants (most marks); B — tests must fail when
# you break the invariant (verified by the marker breaking it deliberately);
# C — the comparison must be *measured*, not asserted; D — reasoning, not numbers.

# %% [markdown]
# ## 18. Further Reading and References
#
# **Books**
# - Gamma, E., Helm, R., Johnson, R., Vlissides, J. *Design Patterns*, Addison-Wesley,
#   1994. Introduction (pp. 1–31) — "favour composition over inheritance".
# - Martin, R. C. *Clean Code*, Prentice Hall, 2008. Ch. 6 (objects vs data
#   structures), Ch. 10 (classes).
# - Larman, C. *Applying UML and Patterns*, 3rd ed., Prentice Hall, 2004.
#   Ch. 17 (GRASP: assigning responsibilities).
# - Phillips, D. *Python 3 Object-Oriented Programming*, 3rd ed., Packt, 2018.
# - Ramalho, L. *Fluent Python*, 2nd ed., O'Reilly, 2022. Ch. 1 (data model),
#   Ch. 5 (data class builders), Ch. 12–13 (subclassing, interfaces/protocols).
#
# **Official documentation**
# - `abc` — <https://docs.python.org/3/library/abc.html>
# - `dataclasses` — <https://docs.python.org/3/library/dataclasses.html>
# - `decimal` — <https://docs.python.org/3/library/decimal.html>
# - `typing.Protocol` (PEP 544) — <https://peps.python.org/pep-0544/>
# - Python data model / MRO — <https://docs.python.org/3/reference/datamodel.html>
#
# **Next:** `SE03_SOLID_Principles.ipynb` — the five principles that make these
# classes changeable.
