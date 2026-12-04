# %% [markdown]
# # SE05 — UML and Software Modeling
#
# **Software Engineering and System Design · Module 5 of 13 · 8 study hours**
#
# ---
#
# A model is a **deliberate simplification** that answers one question. UML (Unified
# Modeling Language) is not a drawing standard for decoration; each diagram type
# answers a *different* question, and using the wrong one wastes everyone's time.
#
# | Diagram | Answers | Audience |
# |---|---|---|
# | Use case | *Who* wants *what*, and why? | stakeholders, product owners |
# | Class | What are the *types* and their relationships? | developers |
# | Object | What does the system look like *at one moment*? | debugging, teaching |
# | Sequence | *In what order* do messages flow for one scenario? | developers, testers |
# | Activity | What is the *flow of work*, with decisions and concurrency? | analysts, developers |
# | State machine | What *states* can one object be in, and what moves it? | developers |
# | Component | What are the *deployable/ replaceable units* and their interfaces? | architects |
# | Deployment | What runs *where*? | operations, architects |
# | Package | How is the model *grouped*? | architects |
#
# Recurring example: a **university management system** (students, faculty,
# courses, sections, enrolment, examinations, results). We use it in every diagram
# so you can see the same system at nine levels of abstraction.
#
# **Tooling note.** All diagrams here are given as **source text** — Mermaid for
# inline rendering on GitHub/MkDocs, PlantUML for full UML fidelity. Sources live in
# `diagrams/`. Rendering PlantUML requires Java (`java -jar plantuml.jar`), which is
# optional; the Mermaid versions render everywhere with no install.

# %% [markdown]
# ## 1. Introduction
#
# The diagrams in this module are not documentation for its own sake: each one is a
# tool for settling a specific argument — scope, structure, message order, state, or
# deployment — before the argument becomes an expensive change in code. Every diagram
# is given as reviewable source text, and every one is paired with the question it
# answers.
#
# By the end you will be able to choose the right diagram, read multiplicities and
# relationship types correctly, and criticise a model for what it omits.
#
# ## 2. Learning Objectives
#
# | # | Objective | Bloom's level |
# |---|---|---|
# | LO5.1 | Explain the purpose of each UML diagram type and select the right one for a question. | Understand / Apply |
# | LO5.2 | Read and write class diagrams with correct multiplicity and relationship notation. | Apply |
# | LO5.3 | Distinguish association, aggregation, composition, generalization, realization and dependency **semantically**. | Analyse |
# | LO5.4 | Model a scenario as a sequence diagram with lifelines, messages and fragments. | Apply |
# | LO5.5 | Model object behaviour as a state machine and identify unreachable/dead-end states. | Analyse |
# | LO5.6 | Produce Mermaid and PlantUML sources and validate them. | Apply |
# | LO5.7 | Critique a model: what it omits, and whether the omission is justified. | Evaluate |

# %% [markdown]
# ## 3. Prerequisites
#
# - Modules 2–4 (classes, relationships, patterns). You cannot draw a useful class
#   diagram without knowing what composition *means*.
# - A text editor; no UML tool installation required.
# - Optional: `plantuml.jar` for rendering `.puml` files (see `diagrams/README.md`).

# %% [markdown]
# ## 4. Detailed Conceptual Explanations
#
# ### 4.1 Why model at all
#
# Boehm's data (Module 1) says defects found late cost more. A model is the cheapest
# place to find a design defect: an hour with a class diagram can reveal a circular
# dependency that would cost a week to unwind in code.
#
# Models also serve as **contracts**: a sequence diagram agreed with a mobile team
# prevents a month of "that's not what the API does" arguments.
#
# **Anti-pattern:** modelling everything. A 400-class diagram nobody reads is worse
# than three focused ones. Model *the part that is uncertain or contended*.
#
# ### 4.2 Structural vs behavioural
#
# - **Structural** (static): what exists — class, object, component, deployment,
#   package, composite structure, profile.
# - **Behavioural** (dynamic): what happens — use case, activity, state machine,
#   sequence, communication, timing, interaction overview.
#
# A useful rule: *structure first, then behaviour on the risky scenarios.*
#
# ### 4.3 Use-case diagrams
#
# **Purpose:** scope. What the system does for whom. **Not** a design artifact.
#
# Notation: stick figure = actor (a **role**, not a person — one person may be
# several actors); ellipse = use case; system boundary rectangle; lines =
# associations; `<<include>>` = always part of; `<<extend>>` = optional variation
# at an extension point; generalization between actors.
#
# **Common error:** drawing internal steps as use cases ("Validate password"). A
# use case is a *goal of an actor*, not a function. If the actor does not wake up
# wanting it, it is not a use case.
#
# ### 4.4 Class diagrams and the six relationships
#
# | Relationship | Notation | Meaning | Java/Python |
# |---|---|---|---|
# | Association | plain line, optional arrow, multiplicity | objects know each other | field reference |
# | Aggregation | hollow diamond at the whole | has-a, part can exist alone | field holding a reference passed in |
# | Composition | filled diamond at the whole | owns-a, part dies with whole | created inside the whole |
# | Generalization | hollow triangle, solid line | is-a (class) | `class B(A)` |
# | Realization | hollow triangle, **dashed** line | implements interface | `class B(Protocol)` |
# | Dependency | dashed arrow | uses temporarily | parameter/local |
#
# **Multiplicity** is where marks are lost:
#
# | Notation | Meaning |
# |---|---|
# | `1` | exactly one |
# | `0..1` | zero or one (optional) |
# | `*` or `0..*` | zero or more |
# | `1..*` | one or more |
# | `2..5` | a range |
#
# Multiplicity is read **from the perspective of the far end**: `Student "1" -- "0..*" Enrollment`
# means *one student has zero-or-many enrolments*.
#
# ### 4.5 Object diagrams
#
# A snapshot of instances at one moment, with links and attribute values. Use it to
# explain a subtle composite structure, or to document a bug reproduction. Rarely
# worth maintaining in a repository — which is why this module presents one and
# moves on.
#
# ### 4.6 Sequence diagrams
#
# Notation: lifelines (participants), activation bars, synchronous message (filled
# arrowhead), asynchronous (open arrowhead), return (dashed), `alt`/`opt`/`loop`/
# `par` combined fragments, `create`/`destroy`.
#
# **Discipline:** one sequence diagram = **one scenario**, including its failure
# paths via `alt`. A diagram showing "the happy path only" hides the interesting
# design.
#
# ### 4.7 Activity diagrams
#
# Flow of control or work: actions (rounded rectangles), decisions (diamonds),
# forks/joins (bars) for concurrency, start/end nodes, partitions (swimlanes).
#
# Use activity diagrams for **business processes** (enrolment approval, exam
# grading workflow) and for algorithms with concurrency. Use sequence diagrams when
# the *order of messages between objects* is the question.
#
# ### 4.8 State-machine diagrams
#
# States, transitions with `event [guard] / action`, initial (filled circle) and
# final states, composite and orthogonal regions.
#
# Use it when one object's behaviour depends on its history and the number of
# states is small enough to enumerate (order lifecycle, session, document
# approval). If you have 40 states, you need a table, not a diagram.
#
# ### 4.9 Component diagrams
#
# Components (replaceable units with provided/required interfaces), ports,
# connectors. Useful for showing architectural boundaries: "the enrolment
# component requires the identity component's `verify()` interface".
#
# ### 4.10 Deployment diagrams
#
# Nodes (physical/virtual/container), artifacts on nodes, communication paths.
# This is the diagram operations actually reads; in modern practice it is often
# replaced by a Docker Compose file or a Kubernetes manifest — but a diagram still
# communicates intent faster than YAML.
#
# ### 4.11 Package diagrams
#
# Grouping and **dependency direction** between groups. This is where you detect
# cycles (`domain → infra → domain`), which are the structural cause of
# un-testable code. If you draw one diagram for an existing codebase, draw this.
#
# ### 4.12 Model quality checklist
#
# A model is *useful* if, and only if:
#
# 1. It answers a question someone actually asked.
# 2. Every element has a name from the **domain** (not `Manager2`).
# 3. Relationships carry multiplicity where it is knowable.
# 4. It states its **level of abstraction** and what it omits.
# 5. It is version-controlled as text (Mermaid/PlantUML), so it can be diffed.
#
# ### 4.13 Mermaid vs PlantUML
#
# | Aspect | Mermaid | PlantUML |
# |---|---|---|
# | Rendering | Markdown-native (GitHub, GitLab, MkDocs) | needs Java or a server |
# | UML fidelity | good enough for most; partial | near-complete |
# | Sequence diagrams | good | excellent (fragments, activations) |
# | Class diagrams | good | excellent (visibility, stereotypes) |
# | Learning curve | very low | low-moderate |
#
# Course policy: **Mermaid for anything inline** (notebooks, docs, PR descriptions);
# **PlantUML** for diagrams that need precise UML notation (assessment submissions).

# %% [markdown]
# ## 5. Real-World Examples
#
# - **Banking** — a sequence diagram for "transfer between accounts" including the
#   failure fragment where the debit succeeds and the credit fails is the single
#   most valuable model in the system; it *is* the transaction design.
# - **E-commerce** — a state machine for `Order` prevents the "ship a cancelled
#   order" class of bug entirely.
# - **University** — a use-case diagram settles scope disputes ("is alumni access
#   in v1?") before sprint planning.
# - **Microservices** — a component diagram with required/provided interfaces is
#   how you avoid distributed coupling (Module 10).
# - **Legacy rescue** — a package diagram of an inherited codebase reveals cycles;
#   those cycles are the refactoring backlog, in priority order.

# %% [markdown]
# ## 6. Diagrams and Visualizations
#
# ### 6.1 Use case — university management, v1 scope
#
# ```mermaid
# flowchart LR
#     subgraph Actors
#       S([Student])
#       F([Faculty])
#       A([Administrator])
#     end
#     subgraph System[University Management System]
#       UC1(Enrol in course)
#       UC2(View results)
#       UC3(Enter marks)
#       UC4(Manage course catalogue)
#       UC5(Generate transcript)
#     end
#     S --> UC1
#     S --> UC2
#     F --> UC3
#     A --> UC4
#     A --> UC5
#     UC1 -.->|include| UC6(Verify prerequisites)
#     UC5 -.->|include| UC2
# ```
#
# Read it as **scope**: five actor goals, two includes. `Verify prerequisites` is
# included because it is not a goal the student has — it is a step the system must
# perform. Modelling it as a use case is acceptable *only* because it is shared by
# several flows; otherwise it belongs in an activity diagram.
#
# ### 6.2 Class diagram — the core domain
#
# ```mermaid
# classDiagram
#     class Person {
#       <<abstract>>
#       #name: str
#       #email: str
#       +display_name() str
#     }
#     class Student {
#       -roll_no: str
#       -programme: str
#       +gpa() float
#     }
#     class Faculty {
#       -employee_id: str
#       -department: str
#     }
#     class Department {
#       -code: str
#       -name: str
#     }
#     class Course {
#       -code: str
#       -title: str
#       -credits: int
#     }
#     class Section {
#       -term: str
#       -capacity: int
#       +seats_left() int
#     }
#     class Enrollment {
#       -grade: Grade
#       +is_passed() bool
#     }
#     Person <|-- Student
#     Person <|-- Faculty
#     Department "1" *-- "1..*" Course : offers
#     Course "1" *-- "1..*" Section : has
#     Faculty "1" -- "0..*" Section : teaches
#     Student "1" -- "0..*" Enrollment
#     Section "1" -- "0..*" Enrollment
#     Department "1" o-- "0..*" Faculty : employs
# ```
#
# Decisions you should be able to defend, one by one:
#
# - `Person` is abstract: it exists only for shared attributes and the
#   generalization. `Student`/`Faculty` are **not** interchangeable in this domain,
#   so the hierarchy is shallow by design.
# - `Course` is composed into `Department` (`*--`): a course without a department is
#   meaningless here, and a department's deletion takes its courses with it. In a
#   real university, courses often outlive department reorganisations — at which
#   point aggregation `o--` is the honest notation. **The model encodes a policy
#   decision, so state the policy.**
# - `Faculty -- Section` is a plain association: a faculty member exists
#   independently of any section.
# - `Enrollment` is an **association class**: it exists only to carry the
#   student×section relationship with its own attribute (`grade`). This is why you
#   do not put `grades: dict` on `Student`.
#
# ### 6.3 Object diagram — one moment in time
#
# ```mermaid
# flowchart LR
#     s1["s1: Student<br/>roll_no = 2024-CS-017<br/>name = Hina Raza"]
#     sec1["sec1: Section<br/>term = 2026-Fall<br/>capacity = 40"]
#     e1["e1: Enrollment<br/>grade = A"]
#     c1["c1: Course<br/>code = CS201"]
#     s1 --- e1
#     e1 --- sec1
#     sec1 --> c1
# ```
#
# Object diagrams are for *explanation*, not specification. Note the naming
# convention `name: Type` with underlined names in formal UML — Mermaid cannot
# underline, so the type suffix carries the meaning.
#
# ### 6.4 Sequence diagram — enrolment with failure paths
#
# ```mermaid
# sequenceDiagram
#     actor S as Student
#     participant API as EnrollmentAPI
#     participant REG as RegistrationService
#     participant CAT as CatalogueService
#     participant DB as Database
#     S->>API: POST /enrollments {section_id}
#     activate API
#     API->>REG: enroll(student_id, section_id)
#     activate REG
#     REG->>CAT: get_section(section_id)
#     CAT-->>REG: section (capacity, enrolled)
#     alt seats available and prerequisites met
#         REG->>DB: INSERT enrollment
#         DB-->>REG: ok
#         REG-->>API: EnrollmentDTO
#         API-->>S: 201 Created
#     else section full
#         REG-->>API: raise SectionFull
#         API-->>S: 409 Conflict
#     else prerequisite missing
#         REG-->>API: raise PrerequisiteMissing
#         API-->>S: 422 Unprocessable Entity
#     end
#     deactivate REG
#     deactivate API
# ```
#
# Three things this diagram buys you immediately:
#
# 1. The **contract** with the front end (status codes) without reading code.
# 2. The **transaction boundary**: the `INSERT` is inside `RegistrationService`;
#    the capacity check is a separate call to `CAT`, which is where a race
#    condition lives. Two different fixes are needed and they are often confused:
#    a unique constraint on the active enrolment stops *duplicates*, while the
#    *capacity* rule needs the check and the insert in one atomic statement
#    (Module 12 and the capstone ADR-002 show both).
# 3. The decision that failures are **domain exceptions mapped to HTTP**, not
#    `if` chains in the API layer.
#
# ### 6.5 Activity diagram — exam grading workflow
#
# ```mermaid
# flowchart TD
#     A([Start]) --> B[Faculty enters marks per question]
#     B --> C{All questions graded?}
#     C -- no --> B
#     C -- yes --> D[Compute total and grade]
#     D --> E{Moderation required?}
#     E -- yes --> F[Second examiner reviews]
#     F --> G{Agreement?}
#     G -- no --> H[Arbitration meeting]
#     H --> I[Record final marks]
#     G -- yes --> I
#     E -- no --> I
#     I --> J[Publish results]
#     J --> K([End])
# ```
#
# The loop back from `C` and the arbitration branch are the parts a happy-path
# description omits — and they are where deadlines slip.
#
# ### 6.6 State machine — result lifecycle
#
# ```mermaid
# stateDiagram-v2
#     [*] --> Draft
#     Draft --> Submitted: submit()
#     Submitted --> UnderReview: moderator assigned
#     UnderReview --> Published: approve()
#     UnderReview --> Returned: request changes
#     Returned --> Draft: faculty edits
#     Published --> Amended: correction approved
#     Amended --> Published: reissue
#     Published --> [*]
# ```
#
# Every arrow is a method call in code. If `Amended → Published` did not exist, a
# correction would require deleting a published result — an audit failure. **The
# state machine is where you notice the missing transition before the auditor does.**
#
# ### 6.7 Component and deployment
#
# ```mermaid
# flowchart LR
#     subgraph Browser
#       UI[Web UI]
#     end
#     subgraph AppServer["Application server (Docker)"]
#       GW[API Gateway]
#       ENR[Enrollment component]
#       RES[Results component]
#     end
#     subgraph DataTier["Data tier"]
#       PG[(PostgreSQL)]
#       RD[(Redis cache)]
#     end
#     UI -->|HTTPS| GW
#     GW --> ENR
#     GW --> RES
#     ENR --> PG
#     RES --> PG
#     RES --> RD
# ```
#
# ### 6.8 Package diagram — and a cycle
#
# ```mermaid
# flowchart LR
#     API --> DOMAIN
#     DOMAIN --> INFRA
#     INFRA --> DOMAIN
#     style INFRA fill:#fdd
# ```
#
# `DOMAIN → INFRA → DOMAIN` is a **cycle**. It means the domain cannot be compiled,
# tested or understood without the database layer. The fix is Dependency Inversion
# (Module 3): declare the repository interface *in* the domain package and let
# `INFRA` implement it, so the arrow becomes `INFRA → DOMAIN`. Detecting this cycle
# in a diagram takes minutes; discovering it during a rewrite takes weeks.

# %% [markdown]
# ## 7. Python Code Examples
#
# ### 7.1 A tiny model checker for class diagrams
#
# Diagrams drift from code. The pragmatic fix is to *derive* some properties from
# the code and compare. Below we express a class model as data and answer three
# questions every reviewer asks: any cycles? any class with too many dependencies?
# any inheritance deeper than two?

# %%
from __future__ import annotations
from dataclasses import dataclass, field


@dataclass
class ClassModel:
    name: str
    parents: list[str] = field(default_factory=list)
    associations: list[tuple[str, str]] = field(default_factory=list)   # (target, multiplicity)
    compositions: list[tuple[str, str]] = field(default_factory=list)
    responsibilities: list[str] = field(default_factory=list)


UNIVERSITY = {
    "Person": ClassModel("Person", responsibilities=["identity"]),
    "Student": ClassModel("Student", parents=["Person"], responsibilities=["enrolment"]),
    "Faculty": ClassModel("Faculty", parents=["Person"], responsibilities=["teaching"]),
    "Department": ClassModel("Department", compositions=[("Course", "1..*")]),
    "Course": ClassModel("Course"),
    "Section": ClassModel("Section", compositions=[("Enrollment", "0..*")],
                          associations=[("Faculty", "0..1")]),
    "Enrollment": ClassModel("Enrollment", associations=[("Student", "1"), ("Grade", "1")]),
    "Grade": ClassModel("Grade"),
}


def dependency_graph(model: dict[str, ClassModel]) -> dict[str, set[str]]:
    g: dict[str, set[str]] = {k: set() for k in model}
    for name, cm in model.items():
        g[name].update(cm.parents)
        g[name].update(t for t, _ in cm.associations)
        g[name].update(t for t, _ in cm.compositions)
    return g


def find_cycles(graph: dict[str, set[str]]) -> list[list[str]]:
    """Return dependency cycles (DFS with a stack, iterative to avoid recursion limits)."""
    seen: set[str] = set()
    cycles: list[list[str]] = []
    for start in graph:
        stack: list[tuple[str, list[str]]] = [(start, [start])]
        while stack:
            node, path = stack.pop()
            for nxt in graph.get(node, ()):
                if nxt in path:
                    cyc = path[path.index(nxt):] + [nxt]
                    if cyc not in cycles:
                        cycles.append(cyc)
                elif nxt not in seen:
                    stack.append((nxt, path + [nxt]))
        seen.add(start)
    return cycles


def depth(model: dict[str, ClassModel], name: str, memo: dict[str, int] | None = None) -> int:
    memo = memo if memo is not None else {}
    if name in memo:
        return memo[name]
    parents = model[name].parents
    memo[name] = 1 + max((depth(model, p, memo) for p in parents), default=0)
    return memo[name]


g = dependency_graph(UNIVERSITY)
print("cycles:", find_cycles(g))
print("max inheritance depth:", max(depth(UNIVERSITY, n) for n in UNIVERSITY))
fan_out = {n: len(g[n]) for n in g}
print("highest fan-out:", sorted(fan_out.items(), key=lambda kv: -kv[1])[:3])

# Introduce a cycle deliberately, as a package diagram often does:
UNIVERSITY_BAD = dict(UNIVERSITY)
UNIVERSITY_BAD["Grade"] = ClassModel("Grade", associations=[("Enrollment", "1")])
print("with cycle:", find_cycles(dependency_graph(UNIVERSITY_BAD)))

# %% [markdown]
# **Expected output**
#
# ```text
# cycles: []
# max inheritance depth: 2
# highest fan-out: [('Section', 2), ('Enrollment', 2), ('Student', 1)]
# with cycle: [['Enrollment', 'Grade', 'Enrollment']]
# ```
#
# `Enrollment → Grade → Enrollment` is exactly the kind of cycle that appears when
# someone adds a back-reference "for convenience". In code it is benign (Python
# handles it); in a *package* diagram it is fatal for testability.
#
# ### 7.2 Generating Mermaid from the model
#
# Keeping the diagram in sync with the model is a solved problem if you generate
# it. This is how real teams avoid stale architecture diagrams: the source of
# truth is code (or a YAML file), and the diagram is a build artifact.

# %%
ARROWS = {
    "parent": ("<|--", "inheritance"),
    "assoc": ("--", "association"),
    "comp": ("*--", "composition"),
}


def to_mermaid(model: dict[str, ClassModel]) -> str:
    lines = ["classDiagram"]
    for name, cm in model.items():
        lines.append(f"    class {name} {{")
        for r in cm.responsibilities:
            lines.append(f"      +{r}()")
        lines.append("    }")
    for name, cm in model.items():
        for p in cm.parents:
            lines.append(f"    {p} {ARROWS['parent'][0]} {name}")
        for target, mult in cm.associations:
            lines.append(f'    {name} "1" {ARROWS["assoc"][0]} "{mult}" {target} : associates')
        for target, mult in cm.compositions:
            lines.append(f'    {name} "1" {ARROWS["comp"][0]} "{mult}" {target} : owns')
    return "\n".join(lines)


print(to_mermaid(UNIVERSITY))

# %% [markdown]
# **Expected output** (abridged to the first lines)
#
# ```text
# classDiagram
#     class Person {
#       +identity()
#     }
#     class Student {
#       +enrolment()
#     }
#     ...
#     Person <|-- Student
#     Person <|-- Faculty
#     Section "1" *-- "0..*" Enrollment : owns
#     Section "1" -- "0..1" Faculty : associates
#     Enrollment "1" -- "1" Student : associates
#     Enrollment "1" -- "1" Grade : associates
#     Department "1" *-- "1..*" Course : owns
# ```
#
# Paste the output into a ` ```mermaid ` block and GitHub renders it. **This is the
# single highest-value habit in this module**: diagrams that are generated cannot
# lie for long.
#
# ### 7.3 Validating a sequence scenario as a table
#
# A sequence diagram is data: participants, ordered messages, and alternatives.
# Representing it as data lets you *test* the design — for example, assert that
# every error path returns a documented status code.

# %%
from dataclasses import dataclass


@dataclass(frozen=True)
class Message:
    sender: str
    receiver: str
    name: str
    returns: str | None = None


@dataclass
class Scenario:
    name: str
    messages: list[Message]
    http_status: int


enrol_success = Scenario(
    "enrol: success",
    [
        Message("Student", "API", "POST /enrollments"),
        Message("API", "Registration", "enroll()"),
        Message("Registration", "Catalogue", "get_section()", "Section"),
        Message("Registration", "Database", "insert(enrollment)", "ok"),
        Message("API", "Student", "201 Created", "EnrollmentDTO"),
    ],
    201,
)
enrol_full = Scenario(
    "enrol: section full",
    [
        Message("Student", "API", "POST /enrollments"),
        Message("API", "Registration", "enroll()"),
        Message("Registration", "Catalogue", "get_section()", "Section(full)"),
        Message("API", "Student", "409 Conflict", "ProblemDetail"),
    ],
    409,
)

scenarios = [enrol_success, enrol_full]
for sc in scenarios:
    hops = len(sc.messages)
    participants = {m.sender for m in sc.messages} | {m.receiver for m in sc.messages}
    print(f"{sc.name:<24} status={sc.http_status} hops={hops} participants={len(participants)}")

# Design checks a reviewer would otherwise do by eye:
checks = {
    "every scenario ends at the actor": all(sc.messages[-1].receiver == "Student" for sc in scenarios),
    "all 2xx/4xx codes are distinct": len({sc.http_status for sc in scenarios}) == len(scenarios),
    "no scenario exceeds 6 hops": all(len(sc.messages) <= 6 for sc in scenarios),
}
for name, ok in checks.items():
    print(f"{'PASS' if ok else 'FAIL'}  {name}")

# %% markdown
# **Expected output**
#
# ```text
# enrol: success           status=201 hops=5 participants=4
# enrol: section full      status=409 hops=4 participants=3
# PASS  every scenario ends at the actor
# PASS  all 2xx/4xx codes are distinct
# PASS  no scenario exceeds 6 hops
# ```

# %% [markdown]
# ## 8. Expected Outputs
#
# | Section | Artifact | Verification |
# |---|---|---|
# | 6.x | nine diagram sources | each renders in Mermaid Live / GitHub |
# | 7.1 | model checks | no cycles, depth 2, cycle detected when added |
# | 7.2 | generated Mermaid | parses; relationships match the model |
# | 7.3 | scenario table | 3 PASS lines |

# %% [markdown]
# ## 9. Step-by-Step Practical Exercise
#
# **Model the university system's examination module.** Deliver all six artifacts
# below; each is assessed on *decisions defended*, not on prettiness.
#
# **Step 1 — Use cases (scope).** Actors: Student, Faculty, Exam Officer,
# Administrator. Goals: *view exam schedule*, *request re-evaluation*, *publish
# results*, *allocate exam halls*, *assign invigilators*. Mark includes/extends.
#
# **Step 2 — Class diagram.** At least: `Exam`, `ExamSession`, `Hall`, `Seat`,
# `Invigilator`, `ReEvaluationRequest`, `Result`. Decide composition vs association
# for `Hall`↔`Seat` and justify in one sentence each.
#
# **Step 3 — Sequence diagram** for *request re-evaluation*, including the branch
# where the request window has closed (must return 409, not 200).
#
# **Step 4 — State machine** for `ReEvaluationRequest`: `Requested → Paid →
UnderReview → Decided → Closed`, with the transitions that are *not* allowed
# (e.g. `Closed → UnderReview`) stated explicitly.
#
# **Step 5 — Activity diagram** for *allocate exam halls*, including the conflict
# branch when two exams need the same hall at the same time.
#
# **Step 6 — Package diagram** of your implementation with **no cycles**, and a
# sentence on which dependency you inverted to achieve that.

# %%
# A scaffold: fill in the six models and the checks will tell you what is missing.
EXAM_MODEL: dict[str, ClassModel] = {
    "Exam": ClassModel("Exam", compositions=[("ExamSession", "1..*")]),
    "ExamSession": ClassModel("ExamSession"),
}

required = {"Exam", "ExamSession", "Hall", "Seat", "Invigilator", "ReEvaluationRequest", "Result"}
missing = sorted(required - set(EXAM_MODEL))
print("missing classes:", missing or "none")
print("cycle check:", find_cycles(dependency_graph(EXAM_MODEL)) or "clean")
print("depth check:", max((depth(EXAM_MODEL, n) for n in EXAM_MODEL), default=0))

# %% [markdown]
# **Deliverables:** `exam-model.md` containing the Mermaid source for all six
# diagrams plus a 150-word rationale per relationship choice; `exam-model.puml` for
# the class diagram in strict UML; and a `README` note on what you deliberately
# omitted (e.g. payment for re-evaluation) and why.

# %% [markdown]
# ## 10. Common Errors and Troubleshooting
#
# | Problem | Cause | Fix |
# |---|---|---|
# | Diagram does not render on GitHub | Mermaid block not fenced with ` ```mermaid `, or syntax error | check the fenced language tag; paste into Mermaid Live |
# | Mermaid parse error at `class X { +m() }` | `+`/`-` prefixes are types-only in some versions | use the `classDiagram` `+method()` form; avoid `{}` on the same line |
# | PlantUML cannot find Java | no JRE installed | install a JRE, or use the Mermaid version (documented in `diagrams/README.md`) |
# | Multiplicity reads backwards | multiplicity is stated from the *far* end | read the line as a sentence in both directions |
# | Composite and association confused | relationship chosen by looks | ask: "does the part die with the whole?" → composition |
# | Use case diagram becomes a function list | internal steps modelled as use cases | keep only actor goals; push steps into activity diagrams |
# | Sequence diagram has no failure paths | only the happy path modelled | add `alt`/`else` fragments for each documented error |
# | State machine has unreachable state | transition added but never triggered | run a reachability check (Section 7.1's `find_cycles` idea, or a BFS) |
# | Package diagram shows a cycle | domain imports infrastructure | invert with a protocol in the domain package |
# | Model is out of date | hand-maintained | generate it (Section 7.2) or delete it |
#
# **A reachability check you should be able to write**

# %%
def reachable(states: dict[str, set[str]], start: str) -> set[str]:
    seen, stack = {start}, [start]
    while stack:
        for nxt in states.get(stack.pop(), ()):
            if nxt not in seen:
                seen.add(nxt)
                stack.append(nxt)
    return seen


result_lifecycle = {
    "Draft": {"Submitted"},
    "Submitted": {"UnderReview"},
    "UnderReview": {"Published", "Returned"},
    "Returned": {"Draft"},
    "Published": {"Amended"},
    "Amended": {"Published"},
}
all_states = set(result_lifecycle) | {s for v in result_lifecycle.values() for s in v}
print("unreachable:", all_states - reachable(result_lifecycle, "Draft") or "none")
print("dead ends (no outgoing):", {s for s in all_states if not result_lifecycle.get(s)})

# %% [markdown]
# **Expected output**
#
# ```text
# unreachable: none
# dead ends (no outgoing): set()
# ```
#
# Both empty is the healthy answer. Run it on your own state machine: an
# unreachable state is dead documentation, and a dead end is a bug report waiting
# to happen ("why can I never close this?").

# %% [markdown]
# ## 11. Best Practices
#
# - **One diagram, one question.** Title it with the question it answers.
# - **Store diagrams as text** next to the code they describe, in `diagrams/`.
# - **Generate rather than maintain** where possible (code → Mermaid).
# - **Name from the domain.** If a stakeholder cannot understand the names, the
#   model is wrong.
# - **Always show the failure path** in a sequence diagram.
# - **State multiplicities.** "One student has many enrolments" is knowledge; an
#   unlabelled line is a guess.
# - **Delete diagrams that drifted.** A wrong diagram is worse than none.
# - **Prefer a table** over a 40-state diagram; prefer code over a diagram that only
#   restates the code.

# %% [markdown]
# ## 12. Summary and Key Takeaways
#
# - Each UML diagram answers a **different question**; choosing the wrong type is
#   the most common modelling error.
# - **Use case** = scope; **class** = static types; **sequence** = one scenario's
#   message order; **activity** = workflow; **state machine** = one object's history;
#   **component/deployment** = runtime structure; **package** = grouping and
#   dependency direction.
# - The six relationships differ **semantically**; composition means the part dies
#   with the whole, and that is a policy decision you must be able to defend.
# - **Multiplicity is read from the far end** — the classic exam error.
# - A sequence diagram without a failure fragment is documentation of a fantasy.
# - **Cycles in a package diagram** are the structural cause of un-testable code;
#   invert the dependency to break them.
# - Model what is **uncertain or contended**; delete the rest.
# - Generate diagrams from data so they cannot silently drift.

# %% [markdown]
# ## 13. Multiple-Choice Questions
#
# *Answer key: `quizzes/SE05_quiz_answers.md`.*
#
# **Q1.** Which diagram best answers "what can each type of user do with the system?"
# A. class  B. use case  C. sequence  D. deployment
#
# **Q2.** `Library "1" *-- "0..*" BookCopy` means:
# A. a book copy has one library  B. deleting the library deletes its copies
# C. copies may exist without the library  D. the relationship is optional
#
# **Q3.** A dashed arrow with a hollow triangle denotes:
# A. generalization  B. realization (implements an interface)  C. dependency  D. aggregation
#
# **Q4.** In `Student "1" -- "0..*" Enrollment`, the `0..*` is read as:
# A. one student has many enrolments  B. many students share one enrolment
# C. enrolments are optional for the database  D. a student must have at least one
#
# **Q5.** You must show that an order can never go from `Shipped` back to `Paid`.
# The best diagram is:
# A. activity  B. state machine  C. component  D. object
#
# **Q6.** `ExamSession` is created only by `Exam` and is destroyed with it. The
# correct notation is:
# A. association  B. aggregation  C. composition  D. dependency
#
# **Q7.** A package diagram shows `domain → infra` and `infra → domain`. This
# indicates:
# A. correct layering  B. a dependency cycle requiring inversion
# C. composition  D. a missing use case
#
# **Q8.** Which is *not* a reason to prefer Mermaid over PlantUML?
# A. renders in GitHub Markdown  B. no Java runtime needed
# C. full UML stereotyping and profile support  D. lower learning curve
#
# **Q9.** An object diagram is most useful for:
# A. specifying the schema  B. explaining a concrete snapshot or reproducing a bug
# C. deployment planning  D. scope negotiation
#
# **Q10.** The most common defect in student sequence diagrams is:
# A. too many participants  B. omission of alternative/error flows
# C. wrong arrowhead style  D. too many lifelines

# %% [markdown]
# ## 14. Short-Answer Questions
#
# 1. Explain the difference between a use case and an activity diagram, and give a
#    situation where each is the better choice.
# 2. Why is "aggregation vs composition" a *policy* decision rather than a
#    technical one? Use `Department`/`Course` and argue both sides.
# 3. What information does a sequence diagram convey that a class diagram cannot,
#    and vice versa?
# 4. Describe two properties you can check automatically on a state machine and why
#    each matters.
# 5. A colleague says "the code is the model, diagrams are waste". Give the
#    strongest version of that argument and the strongest rebuttal.

# %% [markdown]
# ## 15. Scenario-Based Questions
#
# **S1.** A hospital asks you to model an appointment system before development.
# Which three diagrams do you produce first, in what order, and what does each
# resolve? Justify omitting the rest.
#
# **S2.** You inherit a codebase where `services/` imports `models/`, `models/`
# imports `services/`, and nothing is testable. Describe how a package diagram
# helps you plan the refactor and the smallest first step.
#
# **S3.** Two teams disagree on whether "cancel enrolment" should be allowed after
# the add/drop deadline. Show how a state machine *settles the argument
# objectively* and what you would need from the registrar to finalise it.
#
# **S4.** Your sequence diagram for a payment flow shows 11 participants and no
# error branches. Diagnose two design problems it reveals and propose the
# restructuring.
#
# **S5.** A regulator requires evidence that results can never be edited after
# publication. Which diagram do you submit, what check do you run, and what code
# enforces it?

# %% [markdown]
# ## 16. Programming Exercises
#
# **P1 (basic).** Extend Section 7.1 with `unreachable_states(model, start)` for a
# state machine represented as `dict[str, set[str]]`, and run it on the
# `ReEvaluationRequest` machine from Section 9. Report any dead ends.
#
# **P2 (intermediate).** Write `tools/model_lint.py`: given a Mermaid `classDiagram`
# source file, parse class names and relationships with regular expressions and
# report (a) classes with no relationships, (b) multiplicities containing `*` that
# are not at a plausible end, (c) any relationship naming a class not in the file.
# Test it on `diagrams/*.mmd`.
#
# **P3 (advanced).** Generate a **complete** PlantUML class diagram from your
# Module 2 Assignment domain model using Python `ast` (classes, base classes,
# annotated fields, method signatures). Include visibility mapping (`_x` → `-`,
# `x` → `+`) and write the `.puml` to `diagrams/generated/`. Validate that the file
# renders (if PlantUML is available) or at least that it parses as expected text.

# %% [markdown]
# ## 17. Assignment
#
# **Assignment SE05 — Model Package for the University System (100 marks)**
#
# Produce a coherent model set for **one** subsystem (examination, hostel
# allocation, or fee management), with the following:
#
# | Artifact | Requirement | Marks |
# |---|---|---|
# | Use case diagram | ≥5 actor goals, includes/extends justified | 12 |
# | Class diagram (Mermaid) | ≥10 classes, multiplicities on every relationship, visibility shown | 20 |
# | Class diagram (PlantUML) | same model, strict UML notation | 10 |
# | Object diagram | one teaching snapshot with attribute values | 6 |
# | Sequence diagrams | 2 scenarios, each with ≥2 alternative fragments and status codes | 20 |
# | State machine | one entity's lifecycle + reachability check output | 12 |
# | Activity diagram | one workflow with a conflict/failure branch | 10 |
# | Package diagram | layered, **cycle-free**, with the inversion noted | 10 |
#
# **Penalties:** unstyled "boxes and arrows" with no multiplicities (max 50 % of
# the class-diagram mark); missing failure fragments (max 50 % of the sequence
# mark); a cycle in the package diagram with no explanation (zero for that item).
#
# **Bonus (5 marks, capped at 100):** generate at least one diagram from code and
# show the generator.

# %% [markdown]
# ## 18. Further Reading and References
#
# **Specification and books**
# - Object Management Group. *OMG Unified Modeling Language Specification*,
#   version 2.5.1, 2017 — <https://www.omg.org/spec/UML/2.5.1/>
# - Fowler, M. *UML Distilled*, 3rd ed., Addison-Wesley, 2003. (Still the clearest
#   short guide; read chapters 1–5 and 8.)
# - Larman, C. *Applying UML and Patterns*, 3rd ed., Prentice Hall, 2004.
#   (Iterative modelling; use cases → design.)
# - Booch, Rumbaugh, Jacobson. *The Unified Modeling Language User Guide*, 2nd ed.,
#   Addison-Wesley, 2005.
#
# **Tools**
# - Mermaid documentation — <https://mermaid.js.org/intro/>
# - PlantUML — <https://plantuml.com/>; online server at <https://www.plantuml.com/plantuml/>
# - Mermaid Live Editor — <https://mermaid.live/>
#
# **Next:** `SE06_Software_Testing.ipynb` — how to verify that the model was
# implemented correctly.
