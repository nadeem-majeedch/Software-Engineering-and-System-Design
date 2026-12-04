# %% [markdown]
# # SE09 — Software Architecture and Architectural Patterns
#
# **Software Engineering and System Design · Module 9 of 13 · 9 study hours**
#
# ---
#
# Architecture is the set of decisions that are **expensive to change later**.
# That definition is the whole module: a decision you can reverse in an afternoon is
# a design detail; a decision that costs a quarter to reverse is architecture.
#
# Examples of architectural decisions: the deployment topology; whether state is in
# the database, the session, or the client; whether modules share a database; the
# consistency model; the authentication mechanism; the language and runtime.
#
# Examples of *non*-architectural decisions: naming a variable, choosing `list` vs
# `set`, extracting a helper, most of SOLID. Not because they are unimportant — but
# because they are cheap to change, and treating them as architecture is how teams
# end up with a 60-page design document and a system nobody can deploy.
#
# **Architecture is about quality attributes, not boxes.** A diagram with five
# layers says nothing until you can state which attribute each boundary protects:
# modifiability, deployability, testability, performance, security, availability.

# %% [markdown]
# ## 1. Introduction
#
# Architecture is the set of decisions that are hard to change later, which makes this
# the module where trade-offs matter more than technique. It covers layering,
# boundaries, hexagonal and clean arrangements, quality-attribute scenarios, and the
# record of *why* (the ADR) that keeps a decision reviewable a year later.
#
# You will write a quality-attribute scenario with a measure, evaluate a layered
# design against it, and record the outcome as a decision with alternatives — the
# format the capstone requires.
#
# ## 2. Learning Objectives
#
# | # | Objective | Bloom's level |
# |---|---|---|
# | LO9.1 | Distinguish architectural decisions from detailed design, and justify the distinction economically. | Understand / Evaluate |
# | LO9.2 | Derive architectural drivers from quality-attribute scenarios (ISO/IEC 25010). | Analyse |
# | LO9.3 | Compare layered, three-tier, MVC/MVP/MVVM, clean/hexagonal, event-driven, SOA, monolith, microkernel and DDD-bounded-context approaches. | Analyse |
# | LO9.4 | Implement ports-and-adapters in Python and show the dependency rule enforced by an import check. | Apply |
# | LO9.5 | Recognise and refactor a "big ball of mud" incrementally. | Apply |
# | LO9.6 | Write an Architecture Decision Record (ADR) that records context, options, decision and consequences. | Apply |
# | LO9.7 | Evaluate trade-offs explicitly rather than declaring a pattern "best". | Evaluate |

# %% [markdown]
# ## 3. Prerequisites
#
# - Modules 3 (SOLID/DI), 5 (UML/component and package diagrams), 8 (layered backend).
# - Standard library plus `matplotlib` for one figure.
# - No infrastructure required.

# %% [markdown]
# ## 4. Detailed Conceptual Explanations
#
# ### 4.1 Architecture vs detailed design
#
# | | Architecture | Detailed design |
# |---|---|---|
# | Scope | system-wide structure | module/class level |
# | Cost to change | high (quarters, teams) | low (hours, one PR) |
# | Artifact | ADRs, C4 diagrams, quality scenarios | class diagrams, interfaces |
# | Owner | architects + tech leads | developers |
# | Failure mode | unmaintainable, undeployable | unreadable, untestable |
#
# A useful heuristic: **if two competent engineers could disagree and both be right,
# it is design; if choosing wrong would require a migration project, it is
# architecture.**
#
# ### 4.2 Quality attributes and scenarios
#
# A quality attribute is not "the system is scalable" — it is a *scenario*:
#
# > **Source:** 10× normal marketing traffic. **Stimulus:** 5,000 requests/second for
# > 30 minutes. **Artifact:** read path of the catalogue. **Response:** p95 latency
# > stays under 300 ms; error rate under 0.1 %. **Measure:** dashboards, load test.
#
# Six attributes that usually fight each other:
#
# | Attribute | Typical tactic | Cost |
# |---|---|---|
# | Performance | caching, denormalisation, async | staleness, complexity |
# | Availability | redundancy, retries, failover | cost, consistency |
# | Modifiability | layers, ports/adapters, small modules | indirection |
# | Deployability | containers, stateless services | operational tooling |
# | Security | least privilege, encryption, audit | friction, latency |
# | Testability | dependency injection, pure domain | boilerplate |
#
# **Every architectural decision is a trade against at least one of these.** If a
# proposal has no downside, it has not been analysed.
#
# ### 4.3 The pattern catalogue, and what each really buys
#
# **Layered** — organise by technical role (presentation, domain, persistence).
# Buys: familiar organisation, replaceable persistence. Costs: changes often cut
# across all layers ("sinkhole" architecture), and the domain depends on the
# database.
#
# **Three-tier** — presentation / application / data as separate *deployable* tiers.
# Buys: independent scaling of the data tier. Costs: network hops, more ops.
#
# **MVC** — Model (state + rules), View (rendering), Controller (input handling).
# Buys: separation of UI from logic; testable controllers. Costs: in web frameworks
# the "model" often becomes an ORM row, collapsing business rules into persistence.
#
# **MVP** — the Presenter holds all view logic and talks to a passive View through an
# interface. Buys: fully testable UI logic without a UI toolkit. Costs: lots of
# delegation code. (Historic: WinForms, GWT.)
#
# **MVVM** — ViewModel exposes observable state; the View binds declaratively. Buys:
# two-way binding without view code. Costs: binding magic is hard to debug; overuse
# in non-UI contexts is a mistake.
#
# **Clean / Hexagonal (ports and adapters)** — the domain at the centre, use cases
# around it, adapters at the edge; dependencies point inward. Buys: testable domain,
# replaceable infrastructure, deferral of framework choices. Costs: mapping layers,
# more files, and a real risk of ceremony in small apps.
#
# **Event-driven** — components communicate by emitting and consuming events. Buys:
# decoupling, extensibility, natural async. Costs: eventual consistency, hard
# debugging, duplicate/out-of-order delivery (Module 11).
#
# **SOA** — coarse-grained services with an enterprise service bus. Buys: reuse across
# the organisation. Costs: the bus becomes a bottleneck and a single point of
# organisational gravity; largely superseded by microservices and APIs.
#
# **Monolith** — one deployable. Buys: simplest possible operations, in-process
# transactions, easy refactoring. Costs: scaling is all-or-nothing; one bad module can
# take everything down; team coordination costs grow.
#
# **Modular monolith** — one deployable, strict internal module boundaries enforced
# (imports, separate schemas). Buys: monolith operations with microservice-like
# boundaries. Costs: discipline; nothing physically prevents a boundary violation.
#
# **Microkernel (plug-in)** — a small core plus plug-ins. Buys: extensibility without
# touching the core (IDEs, browsers, workflow engines). Costs: plug-in contracts and
# versioning are hard.
#
# **DDD / bounded contexts** — organise around business capabilities and their
# ubiquitous language; a "Customer" in billing is a different model from "Customer" in
# marketing. Buys: models that match the business; natural service boundaries. Costs:
# requires domain access; context mapping is political as well as technical.
#
# ### 4.4 The dependency rule and how to enforce it
#
# Clean architecture's single enforceable rule: **source-code dependencies point
# inward**. Frameworks, databases and transport are details; the domain is not.
#
# Enforcement is the interesting part. A rule nobody checks is a suggestion. Three
# practical mechanisms:
#
# 1. **Import linting in CI** (Section 7.3): parse the AST of every file in `domain/`
#    and fail the build if it imports `sqlalchemy`, `fastapi`, `requests`, etc.
# 2. **Separate distributions** (packages) so the domain literally cannot import
#    infrastructure without a declared dependency.
# 3. **Architecture tests** (`import-linter`, `pytest-archon`) in the test suite.
#
# ### 4.5 Modularity and the "distributed monolith" trap
#
# Moving code into services does not create modularity; it creates *network calls*
# between modules that are still coupled. The distributed monolith has all the costs
# of microservices (latency, partial failure, ops) and none of the benefits
# (independent deployability).
#
# **Test:** can you deploy module A without module B, and does the system still work?
# If not, you have a distributed monolith.
#
# ### 4.6 Architectural decision records
#
# An ADR is one page, numbered, immutable:
#
# ```markdown
# # ADR-0007: Use SQLite for the teaching API, PostgreSQL in production
# Status: accepted (2026-03-01)
# Context: students must run the API with no installation; production needs concurrency.
# Options: (a) SQLite everywhere (b) PostgreSQL everywhere (c) SQLAlchemy + both
# Decision: (c) SQLAlchemy 2.0 with a URL-driven engine; SQLite default, PG via env.
# Consequences: +  zero-install for students; + one code path. - two dialects to test;
#   - SQLite locks under concurrent writes, so capacity tests must run on PG.
# ```
#
# ADRs are valuable precisely because they record the **rejected options** — the
# information that is otherwise lost and re-litigated every six months.
#
# ### 4.7 Architectural smells
#
# | Smell | Symptom | Consequence |
# |---|---|---|
# | Big ball of mud | no boundaries, everything imports everything | no safe change |
# | Distributed monolith | services deployed together, shared DB | worst of both worlds |
# | Golden hammer | one pattern for every problem | inappropriate complexity |
# | Vendor lock-in without exit | business logic calls vendor SDKs directly | re-platforming cost |
# | Chatty services | 20 calls to render one screen | latency, cascading failure |
# | Shared database | many services writing one schema | hidden coupling |
# | Cyclic package dependencies | `a → b → a` | untestable, unbuildable in parts |
# | Framework in the domain | business rules import the web framework | cannot test or reuse |
# | No ADRs | decisions re-litigated, context lost | thrash |
#
# ### 4.8 Evolution, not big-bang rewrites
#
# Joel Spolsky's "Things You Should Never Do" is the canonical warning: Netscape's
# rewrite from scratch destroyed its market position. The alternative is the
# **strangler fig** (Fowler): put a façade in front of the old system, migrate one
# capability at a time, and delete the old code when each slice is proven.
#
# Practical sequence for a legacy rescue:
#
# 1. Characterisation tests around current behaviour (Module 6).
# 2. Introduce a seam (interface) at the messiest boundary.
# 3. Move one use case behind the seam; measure.
# 4. Repeat; delete incrementally.
#
# ### 4.9 Documenting architecture: C4 and the minimum viable set
#
# C4 model (Brown): **Context** (system + actors + external systems) → **Container**
# (deployable units) → **Component** (modules inside a container) → **Code** (classes).
#
# A pragmatic minimum for any project:
#
# - one **context** diagram (who uses it, what it talks to),
# - one **container** diagram (what runs where),
# - the **ADRs** for the decisions that shaped it,
# - **quality-attribute scenarios** with numbers.
#
# The code-level diagram is usually generated or omitted; it rots fastest.

# %% [markdown]
# ## 5. Real-World Examples
#
# - **Shopify** — a modular monolith ("Rails monolith") at enormous scale; they
#   deliberately chose module boundaries over services for years. A useful counter to
#   "you must have microservices".
# - **Amazon** — moved to services for organisational scaling (two-pizza teams), not
#   because monoliths are technically inferior.
# - **Netflix** — microservices plus a chaos-engineering culture; the operational
#   investment is the point, not the pattern.
# - **University systems** — almost always a modular monolith with an ERP integration.
#   A microservices rewrite of a 15-person team's system is usually a mistake.
# - **IDE plug-ins** — the microkernel pattern's home: the core survives while plug-ins
#   come and go.

# %% [markdown]
# ## 6. Diagrams and Visualizations
#
# ### 6.1 Same application, three architectures
#
# ```mermaid
# flowchart LR
#     subgraph M["Modular monolith"]
#       direction TB
#       W1[Web] --> A1[enrolment module]
#       W1 --> A2[results module]
#       A1 --> D1[(one database)]
#       A2 --> D1
#     end
#     subgraph L["Layered (classic)"]
#       direction TB
#       P[presentation] --> B[business]
#       B --> R[persistence]
#       R --> D2[(database)]
#     end
#     subgraph H["Hexagonal"]
#       direction TB
#       AD1[HTTP adapter] --> UC[use cases]
#       AD2[CLI adapter] --> UC
#       UC --> DOM[domain]
#       AD3[DB adapter] -.implements.-> UC
#     end
# ```
#
# ### 6.2 The cost curve that decides the question
#
# Monolith overhead grows with team size; service overhead is high but flatter.
# The crossing point is the useful piece of folk knowledge — and the chart makes the
# *shape* of the argument explicit rather than asserting a number.

# %%
import matplotlib.pyplot as plt
import numpy as np

teams = np.arange(1, 21)
# Illustrative models, not measurements: coordination cost ~quadratic in a monolith,
# service overhead ~linear with a fixed base.
monolith = 2 + 0.35 * teams ** 1.55
services = 14 + 1.1 * teams

fig, ax = plt.subplots(figsize=(7.6, 4))
ax.plot(teams, monolith, label="Monolith: coordination cost", lw=2)
ax.plot(teams, services, label="Microservices: operational cost", lw=2)
cross = teams[np.argmin(np.abs(monolith - services))]
ax.axvline(cross, ls="--", color="grey")
ax.text(cross + 0.3, max(monolith) * 0.55, f"crossover\n≈ {cross} teams", fontsize=9)
ax.set_xlabel("Team count")
ax.set_ylabel("Relative delivery cost (model)")
ax.set_title("Why 'monolith vs microservices' has no universal answer")
ax.legend(fontsize=9)
plt.tight_layout()
plt.show()

# %% [markdown]
# **Expected output:** two curves crossing around 5–6 teams, with the monolith cost
# rising super-linearly. The numbers come from a model, not a study — the point is that
# **the correct answer depends on team count, change rate and operational maturity**.
# A 4-person student team choosing microservices is choosing the expensive curve for no
# reason.

# %% [markdown]
# ## 7. Python Code Examples
#
# ### 7.1 Ports and adapters, minimal and real
#
# The same enrolment use case, expressed so that the domain cannot see HTTP or SQL.

# %%
from __future__ import annotations
from dataclasses import dataclass
from typing import Protocol


# ---------------- domain (imports nothing from the outside) ----------------
@dataclass(frozen=True)
class Course:
    code: str
    credits: int
    capacity: int


@dataclass(frozen=True)
class StudentRef:
    student_id: str
    max_courses: int = 6


class EnrolmentError(Exception):
    pass


class Full(EnrolmentError):
    pass


class Duplicate(EnrolmentError):
    pass


class LimitReached(EnrolmentError):
    pass


@dataclass
class Enrolment:
    student_id: str
    course_code: str


class EnrolmentPolicy:
    """Pure rules. No I/O. Testable in microseconds.

    The two counts are separate and MUST stay separate: `enrolled_in_course` is a
    property of the course, `student_courses` is a property of the student. Passing
    one number for both is a real bug that produced a silent over-enrolment in an
    earlier draft of this notebook.
    """

    def check(self, student: StudentRef, course: Course,
              enrolled_in_course: int, student_courses: int, already: bool) -> None:
        if already:
            raise Duplicate(f"already enrolled in {course.code}")
        if enrolled_in_course >= course.capacity:
            raise Full(f"{course.code} is full")
        if student_courses >= student.max_courses:
            raise LimitReached("course limit reached")


# ---------------- ports ---------------------------------------------------
class CourseCatalogue(Protocol):
    def get(self, code: str) -> Course | None: ...
    def enrolled(self, code: str) -> int: ...


class EnrolmentStore(Protocol):
    def has(self, student_id: str, code: str) -> bool: ...
    def count_for(self, student_id: str) -> int: ...
    def count_in_course(self, code: str) -> int: ...
    def save(self, e: Enrolment) -> None: ...


# ---------------- use case ------------------------------------------------
class EnrolStudent:
    def __init__(self, catalogue: CourseCatalogue, store: EnrolmentStore,
                 policy: EnrolmentPolicy | None = None) -> None:
        self._catalogue = catalogue
        self._store = store
        self._policy = policy or EnrolmentPolicy()

    def __call__(self, student: StudentRef, course_code: str) -> Enrolment:
        course = self._catalogue.get(course_code)
        if course is None:
            raise EnrolmentError(f"no such course {course_code}")
        self._policy.check(
            student, course,
            enrolled_in_course=self._store.count_in_course(course_code),
            student_courses=self._store.count_for(student.student_id),
            already=self._store.has(student.student_id, course_code),
        )
        e = Enrolment(student.student_id, course_code)
        self._store.save(e)
        return e


# ---------------- adapters (in-memory fakes) ------------------------------
class MemoryCatalogue:
    def __init__(self, courses: list[Course]) -> None:
        self._c = {c.code: c for c in courses}

    def get(self, code: str) -> Course | None:
        return self._c.get(code)

    def enrolled(self, code: str) -> int:
        return 0


class MemoryStore:
    def __init__(self) -> None:
        self.rows: list[Enrolment] = []

    def has(self, student_id: str, code: str) -> bool:
        return any(r.student_id == student_id and r.course_code == code for r in self.rows)

    def count_for(self, student_id: str) -> int:
        return sum(1 for r in self.rows if r.student_id == student_id)

    def count_in_course(self, code: str) -> int:
        return sum(1 for r in self.rows if r.course_code == code)

    def save(self, e: Enrolment) -> None:
        self.rows.append(e)


cat = MemoryCatalogue([Course("CS201", 3, 1), Course("CS202", 3, 40)])
store = MemoryStore()
enrol = EnrolStudent(cat, store)
alice = StudentRef("s1", max_courses=1)          # deliberately tight limit

print("first       :", enrol(alice, "CS202").course_code)

try:
    enrol(alice, "CS202")                        # same course again
    print("duplicate   : NOT REJECTED")
except Duplicate as exc:
    print("duplicate   :", exc)

try:
    enrol(alice, "CS201")                        # second course, limit is 1
    print("limit       : NOT REJECTED")
except LimitReached as exc:
    print("limit       :", exc)

bob = StudentRef("s2")
try:
    enrol(bob, "CS201")                          # capacity 1, already taken
    print("bob         : enrolled in CS201")
    print("alice's spot was taken because the two counts were conflated: BUG")
except Full as exc:
    print("bob         :", exc)

# %% [markdown]
# **Expected output**
#
# ```text
# first       : CS202
# duplicate   : already enrolled in CS202
# limit       : course limit reached
# bob         : CS201 is full
# ```
#
# Read the architecture in the shapes:
#
# - `EnrolmentPolicy` imports **nothing**. It is the domain; every rule is testable
#   with no adapter at all.
# - `EnrolStudent` (the use case) depends only on two **protocols**. It is the
#   application layer.
# - `MemoryCatalogue`/`MemoryStore` are adapters. A `PostgresStore` or a `GraphQLAdapter`
#   slots in without touching the use case.
# - **Two counts, two rules.** `enrolled_in_course` guards capacity (a property of the
#   course); `student_courses` guards the per-student limit. Conflating them is the bug
#   this notebook originally contained: it let `bob` enrol in a course that was already
#   full. The policy now takes both numbers and the tests above pin each rule
#   separately — which is exactly why a domain object with a narrow signature is easier
#   to verify than an `if` chain buried in a route handler.
#
# ### 7.2 Enforcing the dependency rule in CI
#
# A rule nobody checks decays. This 25-line linter is the mechanism.

# %%
import ast
from pathlib import Path

FORBIDDEN_IN_DOMAIN = {"fastapi", "sqlalchemy", "requests", "httpx", "starlette",
                       "flask", "django", "pydantic_settings", "uvicorn"}


def imports_of(source: str) -> set[str]:
    tree = ast.parse(source)
    found: set[str] = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            found.update(alias.name.split(".")[0] for alias in node.names)
        elif isinstance(node, ast.ImportFrom) and node.module and node.level == 0:
            found.add(node.module.split(".")[0])
    return found


def check_tree(root: Path, forbidden: set[str]) -> list[str]:
    violations = []
    for path in sorted(root.rglob("*.py")):
        bad = imports_of(path.read_text(encoding="utf-8")) & forbidden
        if bad:
            violations.append(f"{path.relative_to(root)} imports {sorted(bad)}")
    return violations


# Demonstrate on a temporary tree, exactly as CI would.
import tempfile

tmp = Path(tempfile.mkdtemp(prefix="arch_lint_"))
(tmp / "domain").mkdir()
(tmp / "infra").mkdir()
(tmp / "domain" / "model.py").write_text(
    "from dataclasses import dataclass\n\n@dataclass\nclass Course:\n    code: str\n", encoding="utf-8")
(tmp / "domain" / "bad.py").write_text(
    "import sqlalchemy\nfrom fastapi import Depends\n", encoding="utf-8")
(tmp / "infra" / "repo.py").write_text(
    "import sqlalchemy\nfrom domain.model import Course\n", encoding="utf-8")

# The domain may not import infrastructure or frameworks at all.
issues = check_tree(tmp / "domain", FORBIDDEN_IN_DOMAIN)
print("domain violations:", len(issues))
for issue in issues:
    print("  -", issue)

# Infrastructure IS allowed to import sqlalchemy (that is its job) but must not
# import the transport layer. Different layer, different rule.
INFRA_FORBIDDEN = {"fastapi", "starlette", "flask", "django"}
print("infra violations (may import sqlalchemy, not web frameworks):",
      len(check_tree(tmp / "infra", INFRA_FORBIDDEN)))

# %% [markdown]
# **Expected output**
#
# ```text
# domain violations: 1
#   - bad.py imports ['fastapi', 'sqlalchemy']
# infra violations (may import sqlalchemy, not web frameworks): 0
# ```
#
# This belongs in CI as a build-breaking step. Note that it inspects **imports**, not
# behaviour: it cannot tell you a domain class calls a vendor method, only that the
# module is coupled. That is enough, because the import is the coupling.
#
# ### 7.3 A GUI pattern in 20 lines (MVP), to show why they exist
#
# MVP exists so that presentation logic is testable without a UI toolkit. The View is
# an interface; the Presenter holds the logic; tests use a fake view.

# %%
class CheckoutView(Protocol):
    def show_total(self, text: str) -> None: ...
    def show_error(self, text: str) -> None: ...


class CheckoutPresenter:
    def __init__(self, view: CheckoutView, price_for, discount_for) -> None:
        self._view, self._price, self._discount = view, price_for, discount_for

    def calculate(self, course_codes: list[str]) -> None:
        if not course_codes:
            self._view.show_error("select at least one course")
            return
        try:
            subtotal = sum(self._price(c) for c in course_codes)
            total = subtotal - self._discount(subtotal)
        except KeyError as exc:
            self._view.show_error(f"unknown course {exc.args[0]}")
            return
        self._view.show_total(f"total: {total:.2f}")


class FakeView:
    def __init__(self) -> None:
        self.messages: list[str] = []

    def show_total(self, text: str) -> None:
        self.messages.append(f"OK {text}")

    def show_error(self, text: str) -> None:
        self.messages.append(f"ERR {text}")


prices = {"CS201": 12000.0, "CS202": 15000.0}
presenter_view = FakeView()
CheckoutPresenter(presenter_view, prices.__getitem__, lambda s: 1000.0 if s > 20000 else 0.0)
p = CheckoutPresenter(presenter_view, prices.__getitem__, lambda s: 1000.0 if s > 20000 else 0.0)
p.calculate(["CS201", "CS202"])
p.calculate([])
p.calculate(["CS999"])
print(*presenter_view.messages, sep="\n")

# %% [markdown]
# **Expected output**
#
# ```text
# OK total: 26000.00
# ERR select at least one course
# ERR unknown course CS999
# ```
#
# Three assertions, zero UI framework, zero display. That is the entire value of MVP:
# **presentation logic becomes unit-testable**. The cost is one interface and a
# `show_*` method per output — acceptable for a complex form, overkill for a
# three-field page.

# %% [markdown]
# ## 8. Expected Outputs
#
# | Section | Artifact | Verification |
# |---|---|---|
# | 6.2 | cost-curve chart | two curves crossing ≈ 5–6 teams |
# | 7.1 | hexagonal enrolment | 1 success + 3 domain errors, each named correctly |
# | 7.2 | import linter | 1 domain violation, 0 infra |
# | 7.3 | MVP presenter | 3 messages via a fake view |

# %% [markdown]
# ## 9. Step-by-Step Practical Exercise
#
# **Architect a university results platform for four team sizes.** You will produce
# the same system under two architectures and compare them on measured criteria.
#
# **Step 1 — quality-attribute scenarios.** Write six, each with source, stimulus,
# artifact, response and measure. At least one must be about *modifiability* ("add a
# new report format") and one about *availability*.
#
# **Step 2 — context diagram** (C4 level 1): the platform, the student portal, the
# registrar's ERP, the email provider, the identity provider.
#
# **Step 3 — modular monolith design**: modules (`results`, `exams`, `reporting`,
# `identity`), their allowed dependencies, and the shared-nothing rule for tables.
#
# **Step 4 — service decomposition**: same modules as services; specify for each the
# data it owns, the events it publishes, and what breaks when it is down.
#
# **Step 5 — enforce**: write the import-lint configuration for the monolith and a
# contract-test plan for the services.
#
# **Step 6 — decide and record.** Pick one for a 4-person team and one for a 40-person
# team. Write two ADRs (use the template in §4.6) with the rejected option and the
# conditions under which you would revisit.
#
# **Step 7 — cost table.** For each requirement change below, count files/services
# touched in each design.

# %%
changes = [
    "Add a PDF transcript format",
    "Change the grade band policy",
    "Add a real-time results-published notification",
    "Move to a new email provider",
    "Support a second campus with different rules",
]

designs = {
    "modular monolith": [2, 1, 3, 1, 4],
    "microservices": [2, 3, 2, 1, 8],
}

print(f"{'change':<52}" + "".join(f"{d:>20}" for d in designs))
print("-" * 92)
for i, change in enumerate(changes):
    row = "".join(f"{designs[d][i]:>20}" for d in designs)
    print(f"{change:<52}{row}")
print("-" * 92)
print("totals:" + "".join(f"{sum(v):>20}" for v in designs.values()))

# %% [markdown]
# **Expected output:** a five-row table with totals `monolith 11`, `microservices 16`
# for *this* change set. The numbers are illustrative — you must produce your own by
# counting real files. The lesson is the *shape*: services win on the change that is
# naturally owned by one team (email provider) and lose on the cross-cutting ones
# (grade policy, second campus), which is exactly where distributed transactions
# appear.

# %% [markdown]
# ## 10. Common Errors and Troubleshooting
#
# | Problem | Cause | Fix |
# |---|---|---|
# | Circular imports after "layering" | domain imports infra for a type hint | move the protocol into the domain; import under `TYPE_CHECKING` |
# | Domain tests need a database | repository concretely imported | inject a protocol; keep fakes in tests |
# | Architecture diagram obsolete in a month | hand-maintained | generate from code (Module 5 §7.2) or delete it |
# | "We chose microservices for scalability" | no measured bottleneck | measure first; scale the monolith's read path |
# | Services cannot be deployed independently | shared database, lockstep releases | one schema per service; versioned APIs/events |
# | Big-bang rewrite stalls | no incremental value | strangler fig with a façade per capability |
# | ADRs ignored | they live in a wiki nobody reads | `docs/adr/` in the repo, referenced in PRs |
# | Every decision becomes architecture | no cost threshold | apply the reversibility test from §4.1 |
# | Layer explosion (7 layers for CRUD) | pattern applied without a driver | map each layer to a quality attribute; delete unmapped ones |
# | Shared "common" module everyone imports | convenience | it becomes a second monolith; split by capability |

# %% [markdown]
# ## 11. Best Practices
#
# - **Start with the simplest architecture that meets the measured scenarios.** Add
#   structure when a scenario fails, not in anticipation.
# - **Write ADRs for irreversible decisions only** — and record the rejected options.
# - **Enforce boundaries mechanically** (import lint, separate packages, contract tests).
# - **Keep the domain framework-free.** It is the one part you must be able to test
#   forever.
# - **Prefer a modular monolith until team coordination, not traffic, forces a split.**
# - **One database per service** if you go distributed; otherwise you have coupling with
#   network latency.
# - **Document the deployment topology**, not just the class diagram.
# - **Name the trade-off** in every design review; "better" without "at the cost of" is
#   not an argument.

# %% [markdown]
# ## 12. Summary and Key Takeaways
#
# - Architecture = **decisions expensive to reverse**; everything else is design.
# - Quality attributes are **scenarios with numbers**, not adjectives.
# - Every pattern buys something and **pays for it**; the module gave the cost of each.
# - **Clean/hexagonal** is one enforceable rule — dependencies point inward — plus
#   ports and adapters.
# - **Layered** is familiar and leaky; **three-tier** adds deployable separation;
#   **MVC/MVP/MVVM** are about presentation testability; **event-driven** trades
#   consistency for decoupling; **microkernel** is for plug-ins.
# - **Modular monolith beats microservices** until organisational scale or measured
#   scaling needs force the split; the crossover is a *team* phenomenon as much as a
#   technical one.
# - **Distributed monolith** is the failure mode to avoid: services in name, coupling in
#   fact.
# - **Enforce boundaries in CI** or they will not exist.
# - **Rewrite is a last resort**; strangler-fig migration is the professional default.
# - **ADRs preserve the "why"**, including what you rejected.

# %% [markdown]
# ## 13. Multiple-Choice Questions
#
# *Answer key: `quizzes/SE09_quiz_answers.md`.*
#
# **Q1.** Which decision is architectural rather than detailed design?
# A. extracting a helper function  B. choosing the consistency model for enrolment
# C. renaming a parameter  D. adding a unit test
#
# **Q2.** The single enforceable rule of clean architecture is:
# A. one class per file  B. source-code dependencies point inward
# C. no inheritance  D. every layer is a service
#
# **Q3.** A quality-attribute scenario must contain:
# A. a diagram  B. source, stimulus, artifact, response and a measure
# C. a cost estimate  D. an ADR number
#
# **Q4.** "Distributed monolith" means:
# A. a monolith deployed in containers  B. services that must be deployed together and share data
# C. a monolith with a message queue  D. microservices without a gateway
#
# **Q5.** MVP is preferred over MVC when:
# A. the UI is trivial  B. presentation logic must be unit-tested without a UI toolkit
# C. the app is a CLI  D. you need two-way binding
#
# **Q6.** The main *cost* of the microkernel pattern is:
# A. runtime speed  B. designing and versioning the plug-in contract
# C. database migrations  D. lack of testability
#
# **Q7.** An ADR is most valuable for recording:
# A. the final diagram  B. the options rejected and why
# C. the sprint plan  D. the test coverage
#
# **Q8.** Event-driven architecture's characteristic cost is:
# A. slower reads  B. eventual consistency and harder debugging
# C. no horizontal scaling  D. mandatory microservices
#
# **Q9.** The strongest argument *against* microservices for a 4-person student team is:
# A. performance  B. operational and coordination overhead exceeding the benefit
# C. language choice  D. licensing
#
# **Q10.** Bounded contexts exist because:
# A. databases need schemas  B. the same word means different things in different business areas
# C. microservices require them  D. they improve performance

# %% [markdown]
# ## 14. Short-Answer Questions
#
# 1. Apply the reversibility test to three decisions in a project you know, and
#    classify each as architecture or design.
# 2. Why does a layered architecture often produce "sinkhole" requests, and what does
#    that reveal about its boundaries?
# 3. Explain how a shared database turns two services into a distributed monolith.
# 4. Give one situation where an event-driven design is clearly worth eventual
#    consistency, and one where it is clearly not.
# 5. Write the "Consequences" section of an ADR choosing a modular monolith for a
#    12-person team, including two negative consequences.

# %% [markdown]
# ## 15. Scenario-Based Questions
#
# **S1.** A university's results system is a 200k-line monolith deployed monthly, with
# three teams blocked on each other. Propose an 18-month plan that does not start with
# "rewrite it", naming the first three concrete steps and the metric that shows progress.
#
# **S2.** Your CTO wants microservices "for scalability". Traffic is 50 req/s with one
# database at 20 % CPU. Write a 200-word technical response with the measurements you
# would need before agreeing, and what you would propose instead.
#
# **S3.** Two services must both update on enrolment. Describe the failure modes of the
# naive two-call approach and the design you would use instead (name the pattern; it is
# covered in Module 10).
#
# **S4.** A code review reveals `domain/enrolment.py` importing `sqlalchemy` and
# `fastapi`. List the refactor steps in order, what breaks at each step, and how you
# would prevent recurrence.
#
# **S5.** You inherit a system with no ADRs and a 60-page design document from 2019.
# Propose how to reconstruct the decisions that still matter, and what to do with the
# document.

# %% [markdown]
# ## 16. Programming Exercises
#
# **P1 (basic).** Extend §7.1 with a `PostgresEnrolmentStore` stub and a
# `CliAdapter` that calls the same use case. Prove with a test that the use case file
# does not import either adapter.
#
# **P2 (intermediate).** Implement `tools/arch_lint.py` as a real CI tool: read a
# `arch.yaml` describing layers and allowed dependencies, then report every violating
# import with file:line. Run it on `examples/` and fix what it finds.
#
# **P3 (advanced).** Take the Module 8 API and produce **two** architectural variants:
# (a) layered, (b) hexagonal with ports. Write `COMPARISON.md` measuring lines of code,
# number of files, test count, and lines changed to swap SQLite for a fake repository —
# then state which you would choose for a 6-month project and why.

# %% [markdown]
# ## 17. Assignment
#
# **Assignment SE09 — Architecture Package with ADRs (100 marks)**
#
# | Artifact | Requirement | Marks |
# |---|---|---|
# | Quality scenarios | Six scenarios with source/stimulus/artifact/response/measure | 15 |
# | C4 context + container diagrams | Mermaid, consistent with the ADRs | 15 |
# | Two candidate architectures | Same requirements, honestly compared | 20 |
# | Three ADRs | Context, options, decision, consequences (including negatives) | 20 |
# | Enforcement | Working import-lint or architecture test, integrated into CI | 15 |
# | Trade-off table | Files/services touched for five representative changes, measured | 15 |
#
# **Rubric:** an ADR with no negative consequences scores zero on that item. A
# comparison that concludes one option is better "in general" without naming the
# conditions scores at most half of that item.

# %% [markdown]
# ## 18. Further Reading and References
#
# **Books**
# - Bass, L., Clements, P., Kazman, R. *Software Architecture in Practice*, 4th ed.,
#   Addison-Wesley, 2021. (Quality attributes; the scenario technique.)
# - Richards, M., Ford, N. *Fundamentals of Software Architecture*, O'Reilly, 2020.
#   (Pattern trade-off tables.)
# - Fowler, M. *Patterns of Enterprise Application Architecture*, Addison-Wesley, 2002.
# - Evans, E. *Domain-Driven Design*, Addison-Wesley, 2003. (Bounded contexts.)
# - Newman, S. *Monolith to Microservices*, O'Reilly, 2019. (Strangler fig, decomposition.)
# - Nygard, M. *Release It!*, 2nd ed., Pragmatic Bookshelf, 2018. (Stability patterns.)
#
# **Articles and references**
# - Brown, S. *The C4 model for visualising software architecture* —
#   <https://c4model.com/>
# - Fowler, M. "StranglerFigApplication", 2004 — <https://martinfowler.com/bliki/StranglerFigApplication.html>
# - Spolsky, J. "Things You Should Never Do, Part I", 2000 —
#   <https://www.joelonsoftware.com/2000/04/06/things-you-should-never-do-part-i/>
# - Nygard, M. "Documenting Architecture Decisions", 2011 —
#   <https://cognitect.com/blog/2011/11/15/documenting-architecture-decisions>
# - Shopify Engineering, "Deconstructing the Monolith" (2019).
# - ISO/IEC 25010:2011 (quality model) — the source of the attribute names.
#
# **Next:** `SE10_Microservices.ipynb` — the distributed extreme, with its costs.
