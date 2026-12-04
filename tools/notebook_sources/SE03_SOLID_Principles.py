# %% [markdown]
# # SE03 — SOLID Principles and Clean Code
#
# **Software Engineering and System Design · Module 3 of 13 · 9 study hours**
#
# ---
#
# Module 2 gave you objects. This module gives you the *rules of thumb* that
# decide whether an object model survives its second year.
#
# SOLID is five principles, popularised by Robert C. Martin from earlier work by
# Barbara Liskov (1987), Bertrand Meyer (1988) and Martin himself (1996–2000).
# They are **not laws**. They are heuristics that reduce the cost of change, and
# like all heuristics they can be over-applied — a codebase with 200 interfaces
# and one implementation each is a well-known failure mode called
# **over-abstraction**. This module therefore presents each principle *with its
# cost*.
#
# | Letter | Principle | Protects against |
# |---|---|---|
# | **S** | Single Responsibility | classes with many reasons to change |
# | **O** | Open/Closed | editing working code to add features |
# | **L** | Liskov Substitution | subtypes that break their parent's contract |
# | **I** | Interface Segregation | clients forced to depend on unused methods |
# | **D** | Dependency Inversion | business rules tied to databases and vendor SDKs |
#
# The unifying metric is **the blast radius of a change**. Every principle answers
# one question: *if requirement X changes, how many files must I open?*

# %% [markdown]
# ## 1. Introduction
#
# Each principle below is introduced as an answer to one question: *if this
# requirement changes, how much code must I touch, and how likely am I to break
# something I did not intend to touch?* That question is the whole point, and it is
# why every section shows the violation, the refactor, and the price of the refactor.
#
# Work through the code examples in order: they are a single argument that arrives at
# dependency inversion, which Module 9 turns into an architecture.
#
# ## 2. Learning Objectives
#
# | # | Objective | Bloom's level |
# |---|---|---|---|
# | LO3.1 | Explain each SOLID principle's motivation and identify a violation in real code. | Understand / Analyse |
# | LO3.2 | Refactor a violation into a compliant design and justify the change. | Apply |
# | LO3.3 | Distinguish SRP from "one method per class", and OCP from "no edits ever". | Evaluate |
# | LO3.4 | Detect Liskov violations by contract (preconditions, postconditions, invariants), not by syntax. | Analyse |
# | LO3.5 | Apply DRY/KISS/YAGNI without collapsing unrelated code into shared helpers. | Apply |
# | LO3.6 | Implement dependency injection and explain its testability benefit with a concrete test. | Apply |
# | LO3.7 | Recognise code smells and select the refactoring that removes each. | Analyse |

# %% [markdown]
# ## 3. Prerequisites
#
# - Module 2 (classes, inheritance, composition, ABCs, `Protocol`).
# - Python 3.10+ for `Protocol` and modern type syntax.
# - `pytest` is introduced in Module 6; this module uses plain `assert` and
#   `unittest.mock` only, so no extra install is required.

# %% [markdown]
# ## 4. Detailed Conceptual Explanations
#
# ### 4.1 What "responsibility" means precisely
#
# A responsibility is **a reason to change**, traced to a stakeholder or a
# requirement source. `Invoice` that computes tax, formats HTML and saves to a
# database has three reasons to change: tax law, design review, and schema
# migration. That is three responsibilities — even though it is one class.
#
# The test is not "how many methods?" but "**who asks for changes?**". Two
# methods changed by the same person for the same reason belong together
# (that is cohesion, Module 2).
#
# **The counter-example matters.** Splitting `Invoice` into
# `InvoiceCalculator`, `InvoiceRenderer`, `InvoiceRepository` is right. Splitting
# `Money.add` and `Money.subtract` into two classes is wrong: arithmetic changes
# for one reason — the definition of arithmetic.
#
# ### 4.2 Open/Closed: the shape of extension
#
# "Open for extension, closed for modification" (Meyer). The practical reading:
# *new* behaviour arrives as *new* code, not as edits to a `switch`/`if` chain
# that five teams depend on.
#
# Three mechanisms, in increasing cost:
#
# 1. **Polymorphism** — a new subclass implements an existing interface.
# 2. **Composition/strategy** — a new object is injected.
# 3. **Plug-in registry** — a new module registers itself (used by frameworks).
#
# **When OCP is wrong:** at the moment of writing, you often do not know the axis
# of change. Premature OCP produces the "abstract factory factory" pathology.
# The professional stance is: *write the `if` chain first; extract the interface
# when the second case arrives and a third is plausible.* That is the
# **rule of three**.
#
# ### 4.3 Liskov Substitution, as a contract
#
# Liskov's formal statement (1987) is about subtypes: if `S` is a subtype of `T`,
# objects of type `T` may be replaced by objects of type `S` without altering
# correctness. Bertrand Meyer restated it as **contract rules**:
#
# | Rule | Meaning |
# |---|---|
# | Preconditions may be **weakened**, never strengthened | a subtype cannot demand more |
# | Postconditions may be **strengthened**, never weakened | a subtype cannot promise less |
# | Invariants of the supertype must be **preserved** | state guarantees hold |
# | The **history constraint** applies | a subtype may not allow state changes the parent forbade |
#
# The classic violation is `Square extends Rectangle`: `setWidth` must also change
# height to keep the square invariant, so code that does
# `r.setWidth(5); r.setHeight(4); assert r.area() == 20` breaks. The *type* is
# fine; the *contract* is not. The fix is not a better `Square`, it is **not
# modelling a square as a rectangle** — use immutable value objects or a shared
# `Shape` interface with `area()`.
#
# ### 4.4 Interface Segregation
#
# No client should be forced to depend on methods it does not use. Symptoms:
# `NotImplementedError` in a subclass, `pass` method bodies, test doubles with 15
# stubs. The fix is *small, role-based* interfaces: `Readable`, `Writable`,
# `Closeable` rather than `FileLike` with everything.
#
# Python's `Protocol` makes this cheap: you can declare a two-method protocol
# that an existing class already satisfies, with **zero changes** to that class.
#
# ### 4.5 Dependency Inversion
#
# Two statements:
#
# 1. High-level modules should not depend on low-level modules; both should
#    depend on abstractions.
# 2. Abstractions should not depend on details; details should depend on
#    abstractions.
#
# The arrow in the source code points *toward* the domain, not toward the
# database. This is what makes a business rule testable without Postgres, and it
# is the foundation of clean/hexagonal architecture (Module 9).
#
# **Dependency injection** is the *mechanism* (pass dependencies in);
# **dependency inversion** is the *principle* (depend on an interface). You can
# inject concretions and still violate DIP — for example by annotating the
# parameter with the concrete class and calling vendor-specific methods on it.
#
# ### 4.6 DRY, KISS, YAGNI
#
# - **DRY** — "every piece of knowledge must have a single, unambiguous,
#   authoritative representation". Note: *knowledge*, not *text*. Two identical
#   `for` loops over different domains are not a DRY violation; a duplicated tax
#   rate is. The failure mode of misapplied DRY is **premature abstraction**:
#   one function with four boolean flags serving five callers.
# - **KISS** — the simplest design that satisfies the *current* requirement.
#   Simplest ≠ fewest characters; it means fewest concepts a new team member must
#   hold in mind.
# - **YAGNI** — do not build for a requirement you do not have. Every speculative
#   abstraction is paid for now and may never be used.
#
# These three pull against OCP and DIP. That tension is the actual skill: *know
# which axis of change is real.*
#
# ### 4.7 Naming
#
# A name is a compressed specification. Rules that pay off:
#
# | Bad | Better | Why |
# |---|---|---|
# | `data`, `info`, `manager`, `util` | `EnrollmentRecord`, `TaxCalculator` | says what it *is* |
# | `flag`, `temp`, `x` | `is_overdue`, `retry_count` | encodes meaning |
# | `get_stuff()` | `active_loans_for(member_id)` | verb + object + unit |
# | `StudentClass` | `Section` | domain word, not a language artifact |
# | `handle()` | `apply_late_fee()` | intent, not mechanism |
#
# Consistency beats cleverness: `get_` vs `fetch_` vs `load_` in one codebase is
# a bug generator. Pick one and enforce it in review.
#
# ### 4.8 Refactoring
#
# Refactoring is a **behaviour-preserving transformation** performed in small,
# verified steps. Two rules make it safe:
#
# 1. **Have tests** (or characterization tests written first).
# 2. **Never mix refactoring with behaviour change in one commit.** A commit that
#    both renames and changes logic cannot be reviewed or bisected.
#
# Named refactorings used in this module: Extract Method, Extract Class, Move
# Method, Replace Conditional with Polymorphism, Introduce Parameter Object,
# Replace Inheritance with Delegation, Extract Interface.
#
# ### 4.9 Code smells
#
# | Smell | Signal | Refactoring |
# |---|---|---|
# | Long method | > ~30 lines, many locals | Extract Method |
# | Large class | many unrelated fields | Extract Class |
# | Long parameter list (> 3–4) | call sites unreadable | Introduce Parameter Object |
# | Divergent change | one class changes for many reasons | Extract Class (SRP) |
# | Shotgun surgery | one change touches many classes | Move Method / consolidate |
# | Feature envy | method uses another object's data more than its own | Move Method |
# | Data clumps | same 3 fields travel together | Extract Class |
# | Primitive obsession | `str` for ids, `float` for money | Value Object |
# | Switch statements on type | repeated `if type ==` | Replace Conditional with Polymorphism |
# | Temporary field | field set only in some paths | Extract Class / null object |
# | Message chains `a.b().c().d()` | Law of Demeter violation | Hide Delegate |
# | Middle man | class only delegates | Remove Middle Man |
#
# Smells are *questions*, not verdicts. A long `match` statement over a closed,
# stable enum is fine; the smell is when it repeats in five files.
#
# ### 4.10 Maintainability and testability as design outputs
#
# A design is maintainable when four properties hold:
#
# 1. **Locality** — a change touches few files.
# 2. **Explicitness** — dependencies are visible in signatures.
# 3. **Determinism** — no hidden clock, randomness or I/O in logic.
# 4. **Observability** — the design exposes seams where tests can observe.
#
# Testability is not a separate quality; it is these four properties measured by
# the act of writing a test. **If a test is hard to write, the design is wrong**,
# not the test.
#
# ### 4.11 Clean architecture (preview)
#
# Layers, from inside out: **entities → use cases → interface adapters →
# frameworks & drivers**. Source-code dependencies point *inward* only. Module 9
# builds this in full; here it is enough to notice that DIP is the mechanism that
# makes the inward arrows possible.

# %% [markdown]
# ## 5. Real-World Examples
#
# **A — Notification fan-out.** `AlertService` that sends email, SMS and Slack by
# calling three SDKs has three reasons to change and cannot be tested offline.
# Invert: `Notifier` protocol; `EmailNotifier`, `SmsNotifier`, `RecordingNotifier`
# (tests). Adding Teams becomes one new class — OCP without editing the service.
#
# **B — Payment provider switch.** A checkout module importing
# `stripe` directly cannot be tested, cannot be swapped, and leaks vendor types
# into the domain. Ports and adapters fix this in one file.
#
# **C — Report export.** `Report` with `to_pdf()`, `to_xlsx()`, `to_html()`
# violates OCP the moment a fourth format appears. A `Renderer` strategy per
# format inverts the dependency and lets finance ship their own renderer.
#
# **D — Student records importer.** One `import_csv()` used for admissions,
# transcripts and fees, with three boolean flags. This is misapplied DRY: the
# three flows share syntax but not *knowledge*. Three small importers with a
# shared CSV-reading utility is the fix.
#
# **E — Django ORM leakage.** Business rules written as queryset methods cannot
# be unit-tested without a database and cannot be reused by a batch job.
# Extracting a domain service that takes a repository protocol fixes both.

# %% [markdown]
# ## 6. Diagrams and Visualizations
#
# ### 6.1 Dependency direction before and after DIP
#
# ```mermaid
# flowchart LR
#     subgraph Before[Without DIP]
#         A1[EnrollmentService] --> B1[(PostgreSQL<br/>via SQLAlchemy)]
#         A1 --> C1[SMTP SDK]
#     end
#     subgraph After[With DIP]
#         A2[EnrollmentService] --> P1{{EnrollmentRepository<br/>Protocol}}
#         A2 --> P2{{Notifier<br/>Protocol}}
#         P1 -.implements.-> R1[SqlEnrollmentRepository]
#         P1 -.implements.-> R2[InMemoryRepository<br/>tests]
#         P2 -.implements.-> R3[EmailNotifier]
#     end
# ```
#
# The dashed arrows are the *inversion*: the implementation depends on the
# abstraction, not the other way round. Notice that the test double
# (`InMemoryRepository`) is a first-class citizen of the architecture, not a hack.
#
# ### 6.2 Blast radius: measuring the effect
#
# Different designs change different numbers of files for the same requirement.
# The chart below encodes the counts used in Section 9's exercise.

# %%
import matplotlib.pyplot as plt
import numpy as np

scenarios = ["Add a\nnotification\nchannel", "Change\npayment\nprovider", "Add a report\nformat", "Swap DB for\na test double"]
baseline = [4, 11, 6, 0]          # tightly coupled design
solid    = [1, 1, 1, 0]          # DIP/OCP-compliant design

x = np.arange(len(scenarios))
w = 0.36
fig, ax = plt.subplots(figsize=(8, 4))
ax.bar(x - w/2, baseline, w, label="Tightly coupled", color="#a4161a")
ax.bar(x + w/2, solid, w, label="SOLID design", color="#2a6f97")
for i, (b, s) in enumerate(zip(baseline, solid)):
    ax.text(i - w/2, b + 0.2, str(b), ha="center", fontsize=9)
    ax.text(i + w/2, s + 0.2, str(s), ha="center", fontsize=9)
ax.set_xticks(x, scenarios, fontsize=8)
ax.set_ylabel("Files changed by the requirement")
ax.set_title("Blast radius of a change (lower is better)")
ax.legend()
ax.set_ylim(0, 12)
plt.tight_layout()
plt.show()

# %% [markdown]
# **Expected output:** four bar pairs; the SOLID design is 1 file for the first
# three scenarios. The fourth scenario is `0` for both because *neither* design
# can be tested without a database — that column is the honest reminder that SOLID
# alone does not produce testability; **injection** does (the fourth column is what
# DIP adds beyond OCP).

# %% [markdown]
# ## 7. Python Code Examples — each principle with a refactor
#
# ### 7.1 SRP — Single Responsibility Principle
#
# **Motivation.** When one class serves three masters, a change for one master can
# break another — and each change requires understanding all three.
#
# **Problematic implementation.**

# %%
from pathlib import Path


class StudentReportBad:
    """One class, four reasons to change: data access, formatting, persistence, email."""

    def __init__(self, student: dict, db_path: str = ":memory:") -> None:
        self.student = student
        self.db_path = db_path

    def load(self) -> dict:
        # data access -------------------------------------------------------
        return {"courses": [{"code": "CS201", "marks": 87}, {"code": "CS202", "marks": 74}]}

    def to_html(self) -> str:
        # presentation ------------------------------------------------------
        rows = "".join(
            f"<tr><td>{c['code']}</td><td>{c['marks']}</td></tr>" for c in self.load()["courses"]
        )
        return f"<h1>{self.student['name']}</h1><table>{rows}</table>"

    def save(self) -> None:
        # persistence -------------------------------------------------------
        Path(self.db_path + ".report.html").write_text(self.to_html(), encoding="utf-8")

    def email_to(self, address: str) -> None:
        # communication (and it would need SMTP credentials) -----------------
        raise RuntimeError(f"would email {address}: cannot be tested offline")


# %% [markdown]
# **Why it is problematic.**
#
# 1. **Four reasons to change**: schema, design, storage format, mail provider.
# 2. **Untestable**: `email_to` raises; `save` writes to disk; `load` pretends to
#    be a database. Any test drags in three subsystems.
# 3. **Unreusable**: a PDF export cannot use `to_html`; a batch job cannot use
#    `load` without the other three.
# 4. **Merge conflicts**: three teams edit one file.
#
# **Refactored implementation.** Four objects, each with one reason to change, and
# a small service that composes them.

# %%
from dataclasses import dataclass
from typing import Protocol


@dataclass(frozen=True)
class CourseResult:
    code: str
    marks: int


@dataclass(frozen=True)
class Student:
    roll_no: str
    name: str


class ResultSource(Protocol):
    """Data access boundary (a port)."""
    def results_for(self, roll_no: str) -> list[CourseResult]: ...


class Renderer(Protocol):
    """Presentation boundary."""
    def render(self, student: Student, results: list[CourseResult]) -> str: ...


class ReportSink(Protocol):
    """Output boundary."""
    def write(self, filename: str, content: str) -> None: ...


class HtmlRenderer:
    def render(self, student: Student, results: list[CourseResult]) -> str:
        rows = "".join(f"<tr><td>{r.code}</td><td>{r.marks}</td></tr>" for r in results)
        return f"<h1>{student.name}</h1><table>{rows}</table>"


class CsvRenderer:
    def render(self, student: Student, results: list[CourseResult]) -> str:
        lines = ["course,marks"] + [f"{r.code},{r.marks}" for r in results]
        return "\n".join(lines)


class InMemorySink:
    def __init__(self) -> None:
        self.written: dict[str, str] = {}

    def write(self, filename: str, content: str) -> None:
        self.written[filename] = content


class ReportService:
    """Composes the three responsibilities; owns none of them."""

    def __init__(self, source: ResultSource, renderer: Renderer, sink: ReportSink) -> None:
        self._source, self._renderer, self._sink = source, renderer, sink

    def export(self, student: Student, filename: str) -> str:
        results = self._source.results_for(student.roll_no)
        content = self._renderer.render(student, results)
        self._sink.write(filename, content)
        return content


class StubSource:
    def __init__(self, data: dict[str, list[CourseResult]]) -> None:
        self._data = data

    def results_for(self, roll_no: str) -> list[CourseResult]:
        return self._data.get(roll_no, [])


student = Student("2024-CS-017", "Hina Raza")
source = StubSource({"2024-CS-017": [CourseResult("CS201", 87), CourseResult("CS202", 74)]})

for renderer in (HtmlRenderer(), CsvRenderer()):
    sink = InMemorySink()
    out = ReportService(source, renderer, sink).export(student, "report")
    print(f"{type(renderer).__name__}: {out.splitlines()[0][:60]} | sink keys={list(sink.written)}")

# %% [markdown]
# **Expected output**
#
# ```text
# HtmlRenderer: <h1>Hina Raza</h1><table><tr><td>CS201</td><td>87</td> | sink keys=['report']
# CsvRenderer: course,marks | sink keys=['report']
# ```
#
# **Comparison.**
#
# | Aspect | Bad | Refactored |
# |---|---|---|
# | Reasons to change per object | 4 | 1 |
# | Testable offline | no | yes (all three are in-memory) |
# | Add PDF export | edit `StudentReportBad` | new `PdfRenderer` |
# | Add S3 storage | edit `save` | new `S3Sink` |
# | Lines to read to understand export | 40 | 12 (`ReportService`) |
# | Cost | — | 4 protocols + 6 classes |
#
# **The cost is real**: more files, more indirection, one more concept. It is
# worth it when the class has multiple stakeholders. For a script run once, it is
# not — that judgement is the skill.
#
# **Practical scenario.** In a university portal, Records wants PDF transcripts,
# the web team wants HTML, and the registrar wants CSV for the state report. The
# refactored shape means each team ships a renderer without touching the service.
#
# ### 7.2 OCP — Open/Closed Principle
#
# **Motivation.** Every edit to a working `if/elif` chain is a chance to break a
# case you did not think about.
#
# **Problematic implementation.**

# %%
class ShippingBad:
    def cost(self, method: str, weight_kg: float, distance_km: float) -> float:
        if method == "standard":
            return 50 + 10 * weight_kg
        elif method == "express":
            return 120 + 25 * weight_kg + 0.5 * distance_km
        elif method == "same_day":
            return 400 + 40 * weight_kg + 1.2 * distance_km
        else:
            raise ValueError(f"unknown shipping method {method}")


# %% [markdown]
# **Why it is problematic.** Adding "drone" means editing a tested method. Worse,
# the *validation* of `distance_km` belongs to a different stakeholder than the
# pricing formula, and both live here. The `else` also treats a configuration typo
# as a runtime failure in production, not at start-up.
#
# **Refactored implementation.**

# %%
from abc import ABC, abstractmethod


class ShippingMethod(ABC):
    """Closed for modification: this contract does not change when methods are added."""

    @abstractmethod
    def cost(self, weight_kg: float, distance_km: float) -> float: ...

    @property
    def name(self) -> str:
        return type(self).__name__


class Standard(ShippingMethod):
    def cost(self, weight_kg: float, distance_km: float) -> float:
        return 50 + 10 * weight_kg


class Express(ShippingMethod):
    def cost(self, weight_kg: float, distance_km: float) -> float:
        return 120 + 25 * weight_kg + 0.5 * distance_km


class SameDay(ShippingMethod):
    def cost(self, weight_kg: float, distance_km: float) -> float:
        return 400 + 40 * weight_kg + 1.2 * distance_km


class Drone(ShippingMethod):                      # added with ZERO edits above
    MAX_KG = 2.0

    def cost(self, weight_kg: float, distance_km: float) -> float:
        if weight_kg > self.MAX_KG:
            raise ValueError("drone delivery is limited to 2 kg")
        return 300 + 60 * weight_kg


class ShippingCalculator:
    def __init__(self, methods: list[ShippingMethod]) -> None:
        self._methods = {m.name: m for m in methods}

    def cost(self, method: str, weight_kg: float, distance_km: float) -> float:
        try:
            m = self._methods[method]
        except KeyError:
            raise ValueError(f"unknown shipping method {method!r}; "
                             f"expected one of {sorted(self._methods)}") from None
        return round(m.cost(weight_kg, distance_km), 2)


calc = ShippingCalculator([Standard(), Express(), SameDay(), Drone()])
# Drone has a 2 kg limit, so each method is exercised within its own constraint.
for name, kg in (("Standard", 5), ("Express", 5), ("SameDay", 5), ("Drone", 2)):
    print(f"{name:<9} {kg}kg/100km -> {calc.cost(name, kg, 100):8.2f}")

try:
    calc.cost("Drone", 5, 100)          # violates the Drone precondition
except ValueError as exc:
    print("error:", exc)

try:
    calc.cost("teleport", 1, 1)
except ValueError as exc:
    print("error:", exc)

# %% [markdown]
# **Expected output**
#
# ```text
# Standard  5kg/100km ->   100.00
# Express   5kg/100km ->   295.00
# SameDay   5kg/100km ->   720.00
# Drone     2kg/100km ->   420.00
# error: drone delivery is limited to 2 kg
# error: unknown shipping method 'teleport'; expected one of ['Drone', 'Express', 'SameDay', 'Standard']
# ```
#
# **Comparison.**
#
# | Aspect | Bad | Refactored |
# |---|---|---|
# | Adding a method | edit a tested branch chain | new class, one line registration |
# | Failure of unknown key | same `ValueError`, no hint | error names valid options |
# | Reuse per-method rules (weight limits) | impossible | encapsulated per class |
# | Cost | — | 1 ABC + 4 classes + registry |
#
# **When the `if` chain is correct:** exactly one shipping method exists and no
# second is planned. Then the ABC is speculation — YAGNI wins.
#
# ### 7.3 LSP — Liskov Substitution Principle
#
# **Motivation.** Inheritance is a promise of substitutability. Breaking it moves
# failures far from the edit.
#
# **Problematic implementation.**

# %%
class Rectangle:
    def __init__(self, w: float, h: float) -> None:
        self._w, self._h = w, h

    def set_width(self, w: float) -> None:
        self._w = w

    def set_height(self, h: float) -> None:
        self._h = h

    def area(self) -> float:
        return self._w * self._h


class Square(Rectangle):
    def __init__(self, side: float) -> None:
        super().__init__(side, side)

    def set_width(self, w: float) -> None:      # must keep w == h: strengthened postcondition
        self._w = self._h = w

    def set_height(self, h: float) -> None:
        self._w = self._h = h


def grow_rectangle(r: Rectangle) -> float:
    r.set_width(5)
    r.set_height(4)
    return r.area()


print("rectangle:", grow_rectangle(Rectangle(1, 1)))
print("square   :", grow_rectangle(Square(1)))     # 16 instead of 20 -> contract broken

# %% [markdown]
# **Why it is problematic.** `grow_rectangle` is written against `Rectangle` and is
# correct for it. Substituting `Square` silently yields 16 instead of 20 — no
# exception, no warning, just a wrong invoice. The violation is *semantic*, which
# is why type checkers cannot catch it.
#
# **Refactored implementation.** Do not model a square as a mutable rectangle.
# Make shapes immutable value objects with a shared `area()` contract.

# %%
from dataclasses import dataclass


@dataclass(frozen=True)
class Shape:
    """Contract: `area()` returns a non-negative float; instances are immutable."""
    def area(self) -> float:                     # pragma: no cover - interface
        raise NotImplementedError


@dataclass(frozen=True)
class ImmutableRectangle(Shape):
    width: float
    height: float

    def __post_init__(self) -> None:
        if self.width <= 0 or self.height <= 0:
            raise ValueError("dimensions must be positive")

    def area(self) -> float:
        return self.width * self.height


@dataclass(frozen=True)
class ImmutableSquare(Shape):
    side: float

    def __post_init__(self) -> None:
        if self.side <= 0:
            raise ValueError("side must be positive")

    def area(self) -> float:
        return self.side ** 2


def total_area(shapes: list[Shape]) -> float:
    return sum(s.area() for s in shapes)


print("total area:", total_area([ImmutableRectangle(5, 4), ImmutableSquare(3)]))
print("no setters:", [m for m in dir(ImmutableSquare(1)) if m.startswith("set_")])

# %% [markdown]
# **Expected output**
#
# ```text
# total area: 29
# no setters: []
# ```
#
# **Comparison.**
#
# | Aspect | Bad | Refactored |
# |---|---|---|
# | Substitution safe | no | yes (`total_area` works for any `Shape`) |
# | Failure mode | silent wrong answer | impossible (no setters, validation) |
# | Extra capability | mutability nobody needed | immutability, hashable, thread-safe |
# | Cost | — | callers must construct new objects to "change" a shape |
#
# **The general rule:** if a subclass must weaken a postcondition or add a
# precondition to be correct, the hierarchy is wrong. Prefer a shared interface
# (`Shape`) over an is-a relationship that is only true in mathematics.
#
# ### 7.4 ISP — Interface Segregation Principle
#
# **Motivation.** Fat interfaces force implementors to stub methods they cannot
# meaningfully provide, and clients to depend on code they never call.
#
# **Problematic implementation.**

# %%
class WorkerBad(ABC):
    @abstractmethod
    def work(self) -> str: ...
    @abstractmethod
    def eat(self) -> str: ...
    @abstractmethod
    def sleep(self) -> str: ...


class HumanWorkerBad(WorkerBad):
    def work(self): return "writing code"
    def eat(self):  return "eating lunch"
    def sleep(self): return "sleeping"


class RobotWorkerBad(WorkerBad):
    def work(self): return "assembling"
    def eat(self):  raise NotImplementedError("robots do not eat")   # <- the smell
    def sleep(self): raise NotImplementedError("robots do not sleep")


# %% [markdown]
# **Why it is problematic.** `RobotWorkerBad` *is* a `WorkerBad` by type but cannot
# honour the contract — an **LSP violation caused by an ISP violation**. Every
# scheduler that takes a `WorkerBad` must now know which implementations can
# `eat()`, so the abstraction has stopped abstracting.
#
# **Refactored implementation.** Split by *role*, and let objects implement the
# roles they actually have.

# %%
class Workable(Protocol):
    def work(self) -> str: ...


class Feedable(Protocol):
    def eat(self) -> str: ...


class Restable(Protocol):
    def sleep(self) -> str: ...


class HumanWorker:
    def work(self): return "writing code"
    def eat(self):  return "eating lunch"
    def sleep(self): return "sleeping"


class RobotWorker:
    def work(self): return "assembling 24/7"


def run_shift(workers: list[Workable]) -> list[str]:
    return [w.work() for w in workers]


def schedule_breaks(workers: list[Feedable]) -> list[str]:
    return [w.eat() for w in workers]


staff = [HumanWorker(), RobotWorker()]
print("shift :", run_shift(staff))
print("breaks:", schedule_breaks([w for w in staff if hasattr(w, "eat")]))

# %% [markdown]
# **Expected output**
#
# ```text
# shift : ['writing code', 'assembling 24/7']
# breaks: ['eating lunch']
# ```
#
# **Comparison.**
#
# | Aspect | Bad | Refactored |
# |---|---|---|
# | `NotImplementedError` | 2 | 0 |
# | Client depends on unused methods | yes | no |
# | Adding a self-charging robot | edit `WorkerBad`? no — new class, but `eat` still lies | new class implementing `Workable` only |
# | Runtime filter needed | `isinstance` chains | none (`Protocol` is structural) |
#
# `Protocol` is ideal here because `RobotWorker` needed **no import** of the
# protocol to satisfy it — structural typing means the dependency goes one way
# only, which is also DIP.
#
# ### 7.5 DIP — Dependency Inversion Principle
#
# **Motivation.** Business rules must be testable and swappable. If
# `EnrollmentService` imports `psycopg2`, your domain is welded to Postgres.
#
# **Problematic implementation.**

# %%
class PostgresEnrollmentRepositoryBad:
    def __init__(self, dsn: str) -> None:
        self.dsn = dsn          # would open a real connection

    def save(self, student_id: str, course_code: str) -> None:
        raise RuntimeError("would connect to PostgreSQL — untestable offline")


class EnrollmentServiceBad:
    def __init__(self) -> None:
        self.repo = PostgresEnrollmentRepositoryBad("postgresql://localhost/uni")

    def enrol(self, student_id: str, course_code: str) -> None:
        self.repo.save(student_id, course_code)     # cannot run in a unit test


# %% [markdown]
# **Why it is problematic.** Three separate problems: (1) the service cannot be
# constructed without a DSN, (2) every test needs a database, (3) the domain now
# knows SQL exists. Note that the *fix* is not "pass the repository in"; you also
# need the parameter's type to be an **abstraction**, or DIP is still violated.
#
# **Refactored implementation.**

# %%
class EnrollmentRepository(Protocol):
    def save(self, student_id: str, course_code: str) -> None: ...
    def courses_for(self, student_id: str) -> list[str]: ...


class CourseCatalogue(Protocol):
    def exists(self, course_code: str) -> bool: ...
    def capacity_left(self, course_code: str) -> int: ...


class Notifier(Protocol):
    def confirm(self, student_id: str, course_code: str) -> None: ...


class DomainError(Exception): ...


class EnrollmentService:
    """High-level policy. Depends only on abstractions (the three protocols)."""

    def __init__(self, repo: EnrollmentRepository, catalogue: CourseCatalogue,
                 notifier: Notifier, max_courses: int = 6) -> None:
        self._repo, self._catalogue, self._notifier = repo, catalogue, notifier
        self._max = max_courses

    def enrol(self, student_id: str, course_code: str) -> None:
        if not self._catalogue.exists(course_code):
            raise DomainError(f"no such course {course_code}")
        if self._catalogue.capacity_left(course_code) <= 0:
            raise DomainError(f"{course_code} is full")
        current = self._repo.courses_for(student_id)
        if course_code in current:
            raise DomainError(f"already enrolled in {course_code}")
        if len(current) >= self._max:
            raise DomainError(f"enrolment limit of {self._max} reached")
        self._repo.save(student_id, course_code)
        self._notifier.confirm(student_id, course_code)


# --- fakes: in-memory, deterministic, no I/O ------------------------------
class InMemoryRepo:
    def __init__(self) -> None:
        self.rows: set[tuple[str, str]] = set()

    def save(self, student_id: str, course_code: str) -> None:
        self.rows.add((student_id, course_code))

    def courses_for(self, student_id: str) -> list[str]:
        return sorted(c for s, c in self.rows if s == student_id)


class FakeCatalogue:
    def __init__(self, seats: dict[str, int]) -> None:
        self._seats = dict(seats)

    def exists(self, course_code: str) -> bool:
        return course_code in self._seats

    def capacity_left(self, course_code: str) -> int:
        return self._seats.get(course_code, 0)


class RecordingNotifier:
    def __init__(self) -> None:
        self.sent: list[tuple[str, str]] = []

    def confirm(self, student_id: str, course_code: str) -> None:
        self.sent.append((student_id, course_code))


repo, cat, notes = InMemoryRepo(), FakeCatalogue({"CS201": 1, "CS202": 0}), RecordingNotifier()
svc = EnrollmentService(repo, cat, notes, max_courses=2)

svc.enrol("S1", "CS201")
print("after success:", repo.courses_for("S1"), "| notified:", notes.sent)

for bad in [("S1", "CS201"), ("S1", "CS202"), ("S1", "CS999")]:
    try:
        svc.enrol(*bad)
    except DomainError as exc:
        print(f"rejected {bad[1]}: {exc}")

svc.enrol("S1", "CS202") if cat.capacity_left("CS202") else print("CS202 still full — enrolling S2 in CS201")
svc.enrol("S2", "CS201")
print("final rows:", sorted(repo.rows))

# %% [markdown]
# **Expected output**
#
# ```text
# after success: ['CS201'] | notified: [('S1', 'CS201')]
# rejected CS201: already enrolled in CS201
# rejected CS202: CS202 is full
# rejected CS999: no such course CS999
# CS202 still full — enrolling S2 in CS201
# final rows: [('S1', 'CS201'), ('S2', 'CS201')]
# ```
#
# **Comparison.**
#
# | Aspect | Bad | Refactored |
# |---|---|---|
# | Constructed without infrastructure | no | yes |
# | Unit-testable | no | yes (12 lines of fakes) |
# | Swap Postgres → SQLite → memory | edit service | one line at composition root |
# | Domain rules readable | buried in SQL | explicit `if` statements |
# | Cost | — | 3 protocols, 3 fakes in tests |
#
# Note the deliberate detail: `svc.enrol("S2", "CS201")` succeeds even though
# `capacity_left` was 1, because **`capacity_left` is a read-only check** and the
# fake does not decrement. In production the *repository* must reserve the seat
# atomically (Module 12: race conditions; Module 8: unique constraints). This
# module keeps the fake simplistic on purpose — but you must know that the
# simplification exists, because "check-then-act" is a classic production bug.
#
# ### 7.6 Measuring injection's testability benefit

# %%
from unittest.mock import Mock

# The service under test, exercised entirely with mocks: no fake classes needed.
mock_repo = Mock(spec=EnrollmentRepository)
mock_cat = Mock(spec=CourseCatalogue)
mock_notify = Mock(spec=Notifier)
mock_cat.exists.return_value = True
mock_cat.capacity_left.return_value = 10
mock_repo.courses_for.return_value = []

EnrollmentService(mock_repo, mock_cat, mock_notify).enrol("S9", "CS201")
print("save called with:", mock_repo.save.call_args)
print("confirm called with:", mock_notify.confirm.call_args)
print("save called exactly once:", mock_repo.save.call_count == 1)

# %% [markdown]
# **Expected output**
#
# ```text
# save called with: call('S9', 'CS201')
# confirm called with: call('S9', 'CS201')
# save called exactly once: True
# ```
#
# `Mock(spec=...)` is not decoration: it makes the mock *fail* if the code calls a
# method the protocol does not declare. That converts a whole class of
# "works in tests, AttributeError in production" bugs into immediate failures.
# Module 6 covers mocks in depth.
#
# ### 7.7 A code-smell detector you can run on your own code

# %%
import ast


def smells(source: str, long_method=40, many_params=4, many_methods=12) -> list[str]:
    """Return human-readable code smells found in a Python source string."""
    found: list[str] = []
    tree = ast.parse(source)
    for node in ast.walk(tree):
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            length = (node.end_lineno or node.lineno) - node.lineno + 1
            if length > long_method:
                found.append(f"long_method: {node.name}() is {length} lines")
            params = len(node.args.args) - (1 if node.args.args else 0)  # drop self
            if params > many_params:
                found.append(f"long_parameter_list: {node.name}() takes {params} params")
            for sub in ast.walk(node):
                if isinstance(sub, ast.If) and isinstance(sub.test, ast.Compare):
                    is_type_cmp = any(
                        isinstance(cmp, ast.Call) and isinstance(cmp.func, ast.Name)
                        and cmp.func.id == "isinstance"
                        for cmp in sub.test.comparators
                    )
                    if is_type_cmp:
                        found.append(f"conditional_polymorphism: isinstance in {node.name}()")
        if isinstance(node, ast.ClassDef):
            methods = [n for n in node.body if isinstance(n, ast.FunctionDef)]
            if len(methods) > many_methods:
                found.append(f"large_class: {node.name} has {len(methods)} methods")
            for m in methods:
                for sub in ast.walk(m):
                    if isinstance(sub, ast.Raise) and isinstance(sub.exc, ast.Call):
                        f = sub.exc.func
                        if isinstance(f, ast.Name) and f.id == "NotImplementedError":
                            found.append(f"refused_bequest: {node.name}.{m.name} raises NotImplementedError")
    return sorted(set(found))


sample = '''
class Blob:
    def do(self, a, b, c, d, e):
        if isinstance(a, int):
            return 1
        return 0
    def other(self):
        raise NotImplementedError
'''
print("\n".join(smells(sample)) or "no smells")

# %% [markdown]
# **Expected output**
#
# ```text
# conditional_polymorphism: isinstance in do()
# long_parameter_list: do() takes 5 params
# refused_bequest: Blob.other raises NotImplementedError
# ```
#
# A real detector (pylint, ruff, radon) does far more, but this 30-line version
# shows the mechanism: **smells are syntactic patterns**, which is why tools can
# find them and why they are only *indicators*. The `isinstance` here might be
# perfectly appropriate — the tool cannot know.

# %% [markdown]
# ## 8. Expected Outputs
#
# | Section | Artifact | Verification |
# |---|---|---|
# | 6.2 | blast-radius bars | SOLID ≈ 1 file for three scenarios |
# | 7.1 | SRP refactor | two renderers produce different first lines |
# | 7.2 | OCP refactor | four costs; unknown method lists valid options |
# | 7.3 | LSP | bad prints 16, refactor prints 29 and no setters |
# | 7.4 | ISP | shift has 2 entries, breaks has 1 |
# | 7.5 | DIP | three rejections with distinct messages |
# | 7.6 | Mock demo | `call('S9','CS201')`, count == 1 |
# | 7.7 | smell detector | three distinct smells |

# %% [markdown]
# ## 9. Step-by-Step Practical Exercise
#
# **Refactor a "God" booking service.** The starter below violates all five
# principles. Your job is to fix them **one at a time**, running the checks after
# each step — that is how refactoring is done in practice.
#
# Violations planted deliberately:
# 1. SRP — it validates, prices, persists, emails and logs.
# 2. OCP — pricing is an `if/elif` on `room_type`.
# 3. LSP — `MemberBooking` overrides `discount()` to raise for students.
# 4. ISP — everything is one 6-method `BookingStore`.
# 5. DIP — it imports a concrete `JsonStore`.

# %%
class BookingStore:                       # ISP: fat interface
    def save(self, b): ...
    def load(self, booking_id): ...
    def send_confirmation(self, email, text): ...   # not a store's job
    def audit(self, message): ...
    def export_csv(self): ...
    def backup(self): ...


class JsonStore(BookingStore):            # DIP: concrete dependency below
    pass


class BookingServiceGod:
    def price(self, room_type: str, nights: int) -> int:
        if room_type == "single":
            return 6000 * nights
        elif room_type == "double":
            return 9500 * nights
        elif room_type == "suite":
            return 18000 * nights
        raise ValueError(room_type)

    def book(self, room_type: str, nights: int, email: str) -> dict:
        total = self.price(room_type, nights)                     # pricing
        JsonStore().save({"room_type": room_type, "nights": nights})  # persistence
        JsonStore().send_confirmation(email, f"Total {total}")     # notification
        JsonStore().audit(f"booked {room_type}")                  # audit
        return {"total": total}


print("starter loaded — refactor it into: RatePolicy, BookingRepository, Notifier, AuditLog, BookingService")
print("target: BookingService must import NO concrete class and pass these checks:")
print("  - price for suite/3 nights == 54000")
print("  - booking a full room raises RoomUnavailable")
print("  - a RecordingNotifier receives exactly one confirmation")

# %% [markdown]
# **Steps.** (1) Extract `RatePolicy` (Strategy) → OCP. (2) Split `BookingStore`
# into `BookingRepository`, `Notifier`, `AuditLog` → ISP. (3) Type the service
# against protocols and inject → DIP. (4) Move validation into a `Booking` value
# object → SRP. (5) Delete the `MemberBooking` override and model discounts as
# policies → LSP. After each step, re-run your assertions; if a step breaks one,
# you have learned where the coupling was.
#
# **Deliverables:** `booking.py`, `test_booking.py` (≥10 tests), and a one-page
# `REFACTORING_NOTES.md` with the diff size per step and the smell each fixed.

# %% [markdown]
# ## 10. Common Errors and Troubleshooting
#
# | Error | Cause | Fix |
# |---|---|---|
# | `NotImplementedError` in production | ISP/LSP violation surfaced | split the interface; do not inherit what you cannot honour |
# | `TypeError: Can't instantiate abstract class` | forgot `@abstractmethod` impl | implement it or remove the inheritance |
# | Mock returns a mock, assertion always passes | no `spec=`, no `return_value` | `Mock(spec=Protocol)`; set returns explicitly |
# | "I injected it but tests still need a DB" | type hint names the concrete class; code calls concrete-only methods | annotate the **protocol** |
# | Circular imports after extracting interfaces | protocols placed in the wrong module | put protocols in a `ports.py` that imports nothing from the app |
# | Over-abstraction: 1 interface, 1 impl, 0 tests | OCP applied speculatively | collapse it; reintroduce at the second case |
# | `AttributeError: 'function' object has no attribute...` from `Mock` | forgot `()` when passing a fake | pass the fake *instance* |
# | Refactor broke behaviour | refactoring mixed with a feature change | revert, split the commit, add a characterization test first |
#
# **Decision checklist before extracting an abstraction**
#
# 1. Are there ≥2 real implementations *today*, or one today and one certain?
# 2. Does the abstraction remove a dependency direction (DIP), or only add a layer?
# 3. Can I name it in domain language (not `IManager`)?
# 4. Will a test get simpler? If not, do not do it.

# %% [markdown]
# ## 11. Best Practices
#
# - **Name the reason to change** in the class docstring. If you cannot, the class
#   is probably two classes.
# - **Inject at the composition root** (one place: `main()`, app factory, or DI
#   container). Never reach for a global.
# - **Protocols over ABCs** at boundaries you do not own; ABCs when you want a
#   runtime guarantee.
# - **Keep interfaces to 1–3 methods.** If it needs 8, it is a module, not a role.
# - **Refactor in green**: tests pass before, tests pass after, behaviour identical.
# - **DRY knowledge, not text.** Duplication is cheaper than the wrong abstraction.
# - **Delete speculative generality.** Unused abstraction is negative value.
# - **Prefer immutability** for value objects — it makes LSP nearly free.
# - **Lint for smells in CI** (ruff `--select` complexity rules, radon for
#   complexity, `pylint` design checks). Automate what you would otherwise argue about.

# %% [markdown]
# ## 12. Summary and Key Takeaways
#
# - SOLID reduces **blast radius**. Every principle is a way to keep a change local.
# - **SRP** = one reason to change, measured by *who requests the change*, not by
#   method count. Splitting arithmetic is over-application.
# - **OCP** = extend by adding code; apply it at the second real case, not the first.
# - **LSP** = honour the contract: no strengthened preconditions, no weakened
#   postconditions, invariants preserved. Immutable value objects make this easy.
# - **ISP** = many small roles beat one fat interface; `Protocol` makes it free.
# - **DIP** = depend on abstractions; **DI** is the mechanism that makes it possible.
#   Testability is the proof, not the goal.
# - **DRY/KISS/YAGNI** are tension with OCP/DIP. The skill is knowing which axis of
#   change is real.
# - **Refactoring** is behaviour-preserving and must never share a commit with a
#   behaviour change.
# - **If a test is hard to write, redesign the code.**

# %% [markdown]
# ## 13. Multiple-Choice Questions
#
# *Answer key: `quizzes/SE03_quiz_answers.md`.*
#
# **Q1.** A class that parses XML, writes CSV and sends email most clearly violates:
# A. LSP  B. SRP  C. ISP  D. YAGNI
#
# **Q2.** Adding `Drone` shipping as a new class with no edits to existing classes demonstrates:
# A. OCP  B. DIP  C. DRY  D. KISS
#
# **Q3.** `Square(Rectangle)` breaks LSP primarily because `Square.set_width`:
# A. is slower  B. strengthens the postcondition so callers' assumptions fail
# C. uses more memory  D. is not `@abstractmethod`
#
# **Q4.** A subclass whose every overridden method raises `NotImplementedError` is evidence of:
# A. correct use of ABCs  B. an ISP violation in the parent interface
# C. good encapsulation  D. high cohesion
#
# **Q5.** Dependency **injection** without dependency **inversion** looks like:
# A. a constructor taking a `Protocol`  B. a constructor taking a concrete class and calling its vendor methods
# C. a factory returning a protocol  D. a test double
#
# **Q6.** The strongest signal that a `Protocol` extraction is premature is:
# A. there are two implementations  B. there is one implementation and no test uses it
# C. a test double exists  D. the protocol has one method
#
# **Q7.** "DRY" is best applied to:
# A. repeated string literals in tests  B. duplicated business knowledge (e.g. a tax rate)
# C. two loops that look similar  D. identical HTML markup
#
# **Q8.** Which smell most directly suggests *Shotgun Surgery*?
# A. one class with 40 methods  B. one requirement change touching 9 files
# C. a method with 7 parameters  D. a `dict` used where a class belongs
#
# **Q9.** A refactoring commit should:
# A. also fix a bug found on the way  B. change no behaviour and keep tests green
# C. be squashed with the feature  D. skip tests for speed
#
# **Q10.** `Mock(spec=SomeProtocol)` is preferable to a bare `Mock()` because:
# A. it is faster  B. attribute calls outside the protocol raise `AttributeError`
# C. it records calls automatically  D. it supports `async`

# %% [markdown]
# ## 14. Short-Answer Questions
#
# 1. Explain why "one method per class" is a poor reading of SRP, with an example.
# 2. Give a case where applying OCP on the first requirement would be a mistake,
#    and state the cost you avoided.
# 3. Restate LSP as three contract rules and give a Python example that violates
#    each (one example may be hypothetical, but must be concrete).
# 4. Explain the difference between dependency injection and dependency
#    inversion, and why a DI container does not guarantee DIP.
# 5. Why does `Protocol` make ISP cheap in Python compared with languages that
#    require explicit `implements` declarations?

# %% [markdown]
# ## 15. Scenario-Based Questions
#
# **S1.** A `PaymentService` imports `stripe`, holds an API key, computes tax,
# writes an audit row and emails a receipt. List five changes you would make and,
# for each, the principle it satisfies and the test that proves it.
#
# **S2.** Your team's `ReportGenerator` has grown to 1,400 lines with 31 methods.
# Two teams (finance, admissions) change it weekly and constantly conflict.
# Propose a decomposition, state how you would sequence it over three sprints, and
# name the risk of doing it in one big-bang refactor.
#
# **S3.** A colleague argues "we should add interfaces for everything now, it's
# cheaper later". Using KISS/YAGNI and the over-abstraction cost model, write a
# 200-word response that concedes the good intention but proposes a decision rule.
#
# **S4.** A library exposes `Storage` with 14 methods; your service uses 2
# (`get`, `put`). A new major version adds 3 more methods to `Storage`, breaking
# your test doubles. Which principle was violated and what is the minimal fix that
# protects you from the next major version?
#
# **S5.** You inherit code where `if user.role == "admin"` appears in 27 places
# and a new role ("auditor") is being introduced. Compare three strategies
# (policy object, role hierarchy, capability flags) on blast radius, test effort
# and risk, and recommend one with justification.

# %% [markdown]
# ## 16. Programming Exercises
#
# **P1 (basic).** Take the `StudentReportBad` class from §7.1 and add a
# `to_markdown()` method **without** touching it (you may not edit the class).
# Then explain in three sentences why you had to modify it anyway, and what that
# proves about its design.
#
# **P2 (intermediate).** Implement `RatePolicy` for the §9 booking service:
# `StandardRate`, `SeasonalRate(surcharge_pct)`, `CorporateRate(discount_pct)`,
# each with `price(room_type, nights)`. Write 8 tests including a
# `pytest.mark.parametrize`-style table (plain loop is acceptable) and a test that
# proves adding a fourth policy requires no edit to `BookingService`.
#
# **P3 (advanced).** Write `tools/coupling_report.py`: given a directory of
# `.py` files, compute for each module its afferent coupling (Ca: who imports it)
# and efferent coupling (Ce), then instability `I = Ce/(Ca+Ce)`. Flag modules with
# `I < 0.2 and Ce > 3` as "unstable but heavily depended on" — the highest-risk
# shape. Run it on `examples/` in this repository and discuss three findings.

# %% [markdown]
# ## 17. Assignment
#
# **Assignment SE03 — SOLID Audit of a Real Codebase (100 marks)**
#
# Work on **your own** previous project of ≥500 lines (or the §9 starter expanded
# to ≥300 lines if you have none).
#
# | Part | Task | Marks |
# |---|---|---|
# | A | Produce an audit table: for each violation found, name the principle, cite file:line, and rate impact (1–5) | 25 |
# | B | Refactor **three** violations, one per principle class (S/O, L/I, D). Each as a separate commit-sized diff with a note on behaviour preservation | 30 |
# | C | Tests: add ≥12 tests that would fail on the *old* code and pass on the new, one per refactor at minimum | 20 |
# | D | Quantify: CBO/LCOM before and after (use §7.6 of Module 2), plus files-changed for a representative new requirement | 15 |
# | E | Cost/benefit: what did the refactor cost (hours, added indirection) and under which future conditions will it pay back? Be honest about where it will not | 10 |
#
# **Rubric:** Part B is judged on *behaviour preservation* — the marker will run
# your old and new code against the same inputs. Part E scores zero for
# unqualified claims that the refactor "improved everything".

# %% [markdown]
# ## 18. Further Reading and References
#
# **Books and papers**
# - Martin, R. C. *Clean Architecture*, Prentice Hall, 2017. Part III (SOLID),
#   Part IV (component principles).
# - Martin, R. C. *Agile Software Development: Principles, Patterns, and
#   Practices*, Prentice Hall, 2002. (Origin of the SOLID acronym.)
# - Liskov, B. "Data Abstraction and Hierarchy", *OOPSLA '87 Addendum*, 1987.
# - Meyer, B. *Object-Oriented Software Construction*, 2nd ed., Prentice Hall,
#   1997. (Design by Contract; open/closed principle.)
# - Fowler, M. *Refactoring*, 2nd ed., Addison-Wesley, 2018. Ch. 3 (code smells),
#   Ch. 6–12 (catalogues).
# - Feathers, M. *Working Effectively with Legacy Code*, Prentice Hall, 2004.
#   (Characterization tests — the prerequisite for refactoring untested code.)
#
# **Official documentation**
# - `typing.Protocol` — <https://docs.python.org/3/library/typing.html#typing.Protocol>
# - `unittest.mock` — <https://docs.python.org/3/library/unittest.mock.html>
# - `abc` — <https://docs.python.org/3/library/abc.html>
#
# **Next:** `SE04_Design_Patterns.ipynb` — named, reusable solutions to the
# problems SOLID leaves you facing repeatedly.
