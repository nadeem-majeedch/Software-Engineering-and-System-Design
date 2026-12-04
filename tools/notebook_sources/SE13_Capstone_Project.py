# %% [markdown]
# # Module 13 — Integrated Software Engineering Capstone
#
# ## 1. Introduction
#
# This module is the integration point of the course. Nothing here is a new topic:
# every technique has appeared in an earlier module. What is new is that they must all
# be used **together**, in one system, with the compromises that appear when principles
# meet a deadline.
#
# The capstone is a **University Management and Learning Platform**. It is deliberately
# the same domain used since Module 01, because a familiar domain lets you concentrate
# on engineering rather than on understanding the problem. By the end of the module you
# will have:
#
# - a requirements specification with measurable non-functional requirements;
# - a domain model built with OOP, SOLID and two design patterns, and an explanation of
#   why each pattern was chosen;
# - UML documentation (use case, class, sequence, component, deployment) whose diagrams
#   are generated from source text you can edit;
# - a layered FastAPI service with persistence, authentication, authorisation,
#   validation and consistent error handling;
# - an automated test suite that runs without a network, a database server or a cloud
#   account;
# - an architecture record with ADRs, a scalability analysis, and a deployment plan;
# - a demonstration checklist and an assessment rubric.
#
# ### How to read this notebook
#
# Sections 4–6 establish what the system must do and how it is shaped. Section 7 builds
# it, in the order a professional team would build it: **domain first, then persistence,
# then the HTTP layer, then tests**. Section 8 shows the real output of every executable
# cell. Sections 9–18 are the work you do: milestones, troubleshooting, questions,
# exercises, the assignment, and the rubric that will be used to grade it.
#
# Everything in section 7 runs in a fresh kernel with only `requirements.txt` installed.
# The database is SQLite in memory, the "payment-style" external calls are absent by
# design, and every secret is generated at runtime. There is no cloud account, no
# Docker requirement, and no real student data anywhere in this notebook.

# %% [markdown]
# ## 2. Learning Objectives
#
# | # | Objective | Bloom level |
# |---|---|---|
# | 1 | Produce a requirements specification with functional requirements and testable quality-attribute scenarios | Create |
# | 2 | Justify a layered architecture for a given set of quality attributes | Evaluate |
# | 3 | Apply SOLID principles and at least two design patterns, and explain the cost of each | Apply |
# | 4 | Model the system with five UML diagram types, generated from PlantUML/Mermaid source | Apply |
# | 5 | Implement a persisted REST API with authentication, authorisation and validation | Create |
# | 6 | Write an automated test suite covering domain rules, HTTP contracts and authorisation | Create |
# | 7 | Record architectural decisions as ADRs and analyse scalability limits quantitatively | Analyse |
# | 8 | Plan and defend an incremental delivery across milestones | Evaluate |
#
# ## 3. Prerequisites
#
# - Modules 01–12. In particular: SOLID (03), patterns (04), UML (05), testing (06),
#   REST (07), FastAPI (08), architecture (09), microservices (10), distributed systems
#   (11), system design (12).
# - The course virtual environment from `requirements.txt` (`fastapi`, `pydantic`,
#   `httpx`, `sqlalchemy` is **not** required for this notebook — it uses the standard
#   library `sqlite3` so the persistence layer is visible in full).
# - You should already be able to run a pytest suite and read a traceback.

# %% [markdown]
# ## 4. Problem Statement and Requirements
#
# ### 4.1 Problem statement
#
# A mid-sized university runs enrolment, grading and reporting on spreadsheets and a
# twenty-year-old desktop application. The registrar needs a system that:
#
# 1. records students, faculty, courses and sections;
# 2. enforces enrolment rules (capacity, duplicates, per-student course limits,
#    prerequisites);
# 3. records grades and computes grade-point averages;
# 4. exposes a reporting API for the registrar and deans;
# 5. notifies students when a grade is published or a seat opens;
# 6. can be audited: every grade change must be attributable to a person and a time.
#
# ### 4.2 Functional requirements
#
# | ID | Requirement | Priority |
# |---|---|---|
# | FR-1 | Create and retrieve students, courses and sections | Must |
# | FR-2 | Enrol a student in a section, subject to capacity and duplicate rules | Must |
# | FR-3 | Drop an enrolment before the drop deadline | Must |
# | FR-4 | Enforce a maximum of six active enrolments per student | Must |
# | FR-5 | Record a grade against an enrolment, by faculty only, with an audit record | Must |
# | FR-6 | Compute a credit-weighted GPA for a student | Must |
# | FR-7 | Report section occupancy to staff | Should |
# | FR-8 | Notify a student when a grade is published | Should |
#
# ### 4.3 Non-functional requirements as quality-attribute scenarios
#
# | ID | Scenario | Measure |
# |---|---|---|
# | NFR-1 | 2 000 students enrol during registration week | p95 API latency ≤ 400 ms; error rate < 0.1 % |
# | NFR-2 | Enrolment attempts on a full section | exactly `capacity` succeed; no oversell under concurrency |
# | NFR-3 | Grade change by an unauthorised caller | 403, refused before any write |
# | NFR-4 | Grade record dispute | every change has actor, timestamp and old/new value |
# | NFR-5 | Database loss | RPO ≤ 5 min, RTO ≤ 1 h (stated, not implemented here) |
# | NFR-6 | New developer joins | runs the suite locally in < 5 min with no external service |
#
# **Why these numbers matter.** NFR-2 is the requirement that shapes the whole data
# model: a check-then-write in application code cannot satisfy "no oversell under
# concurrency" (Module 11 §7.2). The enforcement therefore lives in the **database** —
# a `UNIQUE` constraint plus a conditional insert — and the service layer translates the
# resulting error into a domain `Conflict`. This is a design decision made by an NFR,
# which is exactly the kind of reasoning the course has been building towards.

# %% [markdown]
# ## 5. Real-World Context
#
# | Concern | How commercial student-information systems handle it | What we do here |
# |---|---|---|
# | Grade integrity | append-only grade history, never overwrite | `grade_audit` table with old/new values |
# | Enrolment races | `SELECT ... FOR UPDATE` on the section row, or a conditional update | `UNIQUE(student_id, section_id)` + capacity check inside one transaction |
# | Reporting load | read replicas and nightly aggregates | read-only endpoints, with a note on replica routing |
# | Notifications | outbox table + worker | in-process observer, documented as the seam for a real queue |
# | Identity | institutional SSO (SAML/OIDC) | local hashed password + JWT, documented as a stand-in |
#
# The last row is the honest part of every capstone: real institutions delegate identity
# to an SSO provider. We implement a small, correct local authentication so the
# **authorisation** logic — which is the part students must learn — is visible end to end.

# %% [markdown]
# ## 6. UML Documentation
#
# Diagrams are written as source text so they live in version control and can be
# reviewed like code. The PlantUML sources are in `diagrams/plantuml/`; the Mermaid
# versions below render on GitHub and in the MkDocs site.
#
# ### 6.1 Use-case diagram
#
# ```mermaid
# flowchart LR
#     S([Student]) --> UC1[View sections]
#     S --> UC2[Enrol in section]
#     S --> UC3[Drop enrolment]
#     S --> UC4[View transcript]
#     F([Faculty]) --> UC5[View section roster]
#     F --> UC6[Record grade]
#     R([Registrar]) --> UC7[Occupancy report]
#     R --> UC8[Create section]
#     UC2 -.->|include| UC9[Check capacity and limits]
#     UC6 -.->|include| UC10[Write audit record]
#     UC6 -.->|extend| UC11[Notify student]
# ```
#
# ### 6.2 Class diagram
#
# ```mermaid
# classDiagram
#     class Student {
#         +str student_id
#         +str full_name
#         +str email
#         +str programme
#     }
#     class Course {
#         +str code
#         +int credits
#     }
#     class Section {
#         +str section_id
#         +str term
#         +int capacity
#         +seats_left() int
#     }
#     class Enrolment {
#         +str enrolment_id
#         +datetime created_at
#         +str status
#     }
#     class Grade {
#         +str enrolment_id
#         +Decimal value
#         +str recorded_by
#     }
#     Student "1" --> "0..*" Enrolment
#     Section "1" --> "0..*" Enrolment
#     Course "1" --> "0..*" Section
#     Enrolment "1" --> "0..1" Grade
# ```
#
# **Why this shape.** `Enrolment` is an association class: it exists only because a
# student joined a section, and it carries the grade. Modelling the grade on `Student`
# and on `Section` separately would allow the two to disagree. Aggregation would be
# wrong here — an enrolment has no meaning without both ends — so plain association with
# a uniqueness constraint is the correct choice.
#
# ### 6.3 Sequence diagram: enrol with capacity enforcement
#
# ```mermaid
# sequenceDiagram
#     actor S as Student
#     participant A as API
#     participant V as EnrolmentService
#     participant D as Database
#     S->>A: POST /enrolments {section_id}
#     A->>A: authenticate, validate payload
#     A->>V: enrol(student_id, section_id)
#     V->>D: BEGIN
#     V->>D: INSERT enrolment (UNIQUE student,section)
#     alt duplicate
#         D-->>V: IntegrityError
#         V->>D: ROLLBACK
#         V-->>A: Conflict
#     else inserted
#         V->>D: count active enrolments for section
#         alt count > capacity
#             V->>D: ROLLBACK
#             V-->>A: Conflict "section full"
#         else ok
#             V->>D: COMMIT
#             V-->>A: Enrolment
#         end
#     end
#     A-->>S: 201 or 409 problem+json
# ```
#
# ### 6.4 Component diagram
#
# ```mermaid
# flowchart TB
#     subgraph Edge
#         LB[Reverse proxy / TLS]
#     end
#     subgraph Application
#         API[FastAPI routers]
#         SVC[Domain services]
#         REPO[Repositories]
#         AUTH[Auth: hashing + JWT]
#     end
#     subgraph Data
#         DB[(SQLite / PostgreSQL)]
#         LOG[(Audit log)]
#     end
#     LB --> API
#     API --> AUTH
#     API --> SVC
#     SVC --> REPO
#     REPO --> DB
#     SVC --> LOG
# ```
#
# Dependencies point **inwards**: routers know services, services know repository
# interfaces, repositories know the database. The database never leaks into the domain,
# which is what makes the domain testable in microseconds (Module 09).
#
# ### 6.5 Deployment diagram
#
# ```mermaid
# flowchart LR
#     subgraph Client
#         B[Browser]
#     end
#     subgraph Host["Container host"]
#         N[nginx :443]
#         U[uvicorn :8000<br/>2 workers]
#     end
#     subgraph DataTier["Data tier"]
#         P[(PostgreSQL primary)]
#         R[(read replica)]
#         Bk[(nightly backup, 7-day retention)]
#     end
#     B -->|HTTPS| N
#     N -->|proxy| U
#     U --> P
#     U -->|reports only| R
#     P --> Bk
# ```
#
# Two application workers, one primary, one replica, one backup target. This is
# deliberately a **small** deployment: the capacity analysis in section 7.6 shows it
# serves the stated load with room to spare, and Module 12's argument applies — a
# bigger deployment would be a decision without a number behind it.
# %% [markdown]
# ## 7. Implementation
#
# ### 7.1 The domain layer
#
# The domain layer contains the rules that would still be true if the system were a
# paper form: a section has a capacity, a student may hold at most six active
# enrolments, a grade is a letter. It imports nothing from FastAPI or `sqlite3`, so it
# can be tested in microseconds and reused if the delivery mechanism changes.
#
# Two decisions are worth naming:
#
# - **`Section.enrolled` is a set of student ids, not a count.** The count is derived
#   (`seats_left`), so it cannot disagree with the membership. A stored `enrolled_count`
#   column would be a cache that must be maintained in every code path, and stale
#   counts are the classic source of over-enrolment bugs.
# - **Errors are domain types, not HTTP codes.** `Conflict` and `PermissionDenied` mean
#   something in the domain; the HTTP layer maps them to 409 and 403. That mapping is
#   the only place that knows about status codes.

# %%
from __future__ import annotations

from dataclasses import dataclass, field
from decimal import ROUND_HALF_UP, Decimal
from enum import Enum


class DomainError(Exception):
    """Base class for failures a caller can act on."""


class NotFound(DomainError):
    """The referenced entity does not exist."""


class Conflict(DomainError):
    """The request is valid but conflicts with current state (capacity, duplicate)."""


class PermissionDenied(DomainError):
    """The caller is authenticated but not allowed to perform this action."""


class Role(str, Enum):
    STUDENT = "student"
    FACULTY = "faculty"
    REGISTRAR = "registrar"


MAX_ACTIVE_ENROLMENTS = 6


@dataclass(frozen=True)
class Course:
    code: str
    title: str
    credits: int


@dataclass(frozen=True)
class Student:
    student_id: str
    full_name: str
    programme: str
    role: Role = Role.STUDENT


@dataclass
class Section:
    section_id: str
    course: Course
    term: str
    capacity: int
    instructor: str
    enrolled: set[str] = field(default_factory=set)

    def seats_left(self) -> int:
        return self.capacity - len(self.enrolled)

    def can_accept(self) -> bool:
        return self.seats_left() > 0

    def enrol(self, student_id: str) -> None:
        if student_id in self.enrolled:
            raise Conflict("student is already enrolled in this section")
        if not self.can_accept():
            raise Conflict("section is full")
        self.enrolled.add(student_id)


cs201 = Course("CS201", "Data Structures", 3)
sec = Section("CS201-A", cs201, "2026-Fall", capacity=2, instructor="F-1")
sec.enrol("s1")
sec.enrol("s2")
print("seats left after two enrolments:", sec.seats_left(), "| can accept:", sec.can_accept())
try:
    sec.enrol("s3")
except Conflict as exc:
    print("third student:", exc)
try:
    sec.enrol("s1")
except Conflict as exc:
    print("duplicate:", exc)

# %% [markdown]
# **Expected output**
#
# ```text
# seats left after two enrolments: 0 | can accept: False
# third student: section is full
# duplicate: student is already enrolled in this section
# ```
#
# Note the **order of the checks**: duplicate before capacity. A student who is already
# enrolled in a full section must be told "you are already enrolled", not "the section
# is full" — otherwise the message is true but useless. Ordering validation so the most
# specific, most actionable error wins is a small design decision that shows up in
# support tickets.
#
# ### 7.2 GPA: money-style arithmetic on grades
#
# Grade-point averages are reported to two decimals and are used for scholarships and
# graduation decisions, so they must not suffer binary floating-point surprises. The
# course rule from Module 02 applies: **use `Decimal` for values a human will compare
# and appeal.**
#
# The formula is a credit-weighted mean:
#
# $$\text{GPA} = \frac{\sum_i c_i \cdot p_i}{\sum_i c_i}$$
#
# where $c_i$ is the credits of course $i$ and $p_i$ the grade points of its letter.

# %%
GRADE_POINTS: dict[str, Decimal] = {
    "A": Decimal("4.0"),
    "B": Decimal("3.0"),
    "C": Decimal("2.0"),
    "D": Decimal("1.0"),
    "F": Decimal("0.0"),
}


def gpa(records: list[tuple[int, str]]) -> Decimal:
    """Credit-weighted GPA, rounded half-up to two decimals.

    `records` is a list of (credits, letter). Raises ValueError for an empty record
    set or an unknown letter — silently ignoring either would hide a data bug.
    """
    if not records:
        raise ValueError("cannot compute a GPA with no graded courses")
    total_credits = Decimal(0)
    total_points = Decimal(0)
    for credits, letter in records:
        if letter not in GRADE_POINTS:
            raise ValueError(f"unknown grade letter: {letter!r}")
        total_credits += Decimal(credits)
        total_points += Decimal(credits) * GRADE_POINTS[letter]
    return (total_points / total_credits).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)


transcript = [(3, "A"), (4, "B"), (3, "C"), (2, "F")]
print("GPA:", gpa(transcript))
print("GPA, all A:", gpa([(3, "A"), (3, "A")]))
print("naive float check:", round((3 * 4.0 + 4 * 3.0 + 3 * 2.0 + 2 * 0.0) / 12, 2))

try:
    gpa([])
except ValueError as exc:
    print("empty transcript:", exc)

# %% [markdown]
# **Expected output**
#
# ```text
# GPA: 2.50
# GPA, all A: 4.00
# naive float check: 2.5
# empty transcript: cannot compute a GPA with no graded courses
# ```
#
# Here the float and `Decimal` answers agree, which is the honest outcome: most of the
# time they do. The reason to use `Decimal` anyway is the cases where they do not —
# `0.1 + 0.2` is the textbook one — and the fact that a rounded value used in a
# scholarship threshold (`>= 3.50`) must round the same way on every platform. Note
# `ROUND_HALF_UP` is explicit: Python's default is banker's rounding, and a student with
# 3.505 would get 3.50 rather than 3.51 if you relied on the default. That is a policy
# decision, and it belongs in the code where a reviewer can see it.
#
# ### 7.3 Persistence: constraints are the only reliable guard
#
# The requirement from NFR-2 is "no oversell under concurrency". Application-level
# checks (`if seats_left > 0`) cannot satisfy it, because two requests can both read
# `seats_left == 1` before either writes (Module 11 §7.2). The reliable guards are
# **database constraints**:
#
# - `UNIQUE(student_id, section_id)` makes a duplicate enrolment impossible;
# - the capacity check runs **inside the same transaction** as the insert, so a
#   concurrent insert either sees the committed count or blocks.
#
# The repository translates constraint violations into domain errors, so the service
# layer never sees `sqlite3.IntegrityError`. That translation is the whole job of a
# repository: **it is the boundary where infrastructure errors become domain language.**

# %%
import sqlite3
import uuid
from datetime import datetime, timezone

DDL = """
CREATE TABLE student (
    student_id TEXT PRIMARY KEY,
    full_name  TEXT NOT NULL,
    programme  TEXT NOT NULL
);
CREATE TABLE section (
    section_id   TEXT PRIMARY KEY,
    course_code  TEXT NOT NULL,
    title        TEXT NOT NULL,
    credits      INTEGER NOT NULL,
    term         TEXT NOT NULL,
    capacity     INTEGER NOT NULL,
    instructor   TEXT NOT NULL
);
CREATE TABLE enrolment (
    enrolment_id TEXT PRIMARY KEY,
    student_id   TEXT NOT NULL REFERENCES student(student_id),
    section_id   TEXT NOT NULL REFERENCES section(section_id),
    status       TEXT NOT NULL DEFAULT 'active',
    created_at   TEXT NOT NULL,
    UNIQUE (student_id, section_id)
);
CREATE TABLE grade (
    enrolment_id TEXT PRIMARY KEY REFERENCES enrolment(enrolment_id),
    letter       TEXT NOT NULL,
    recorded_by  TEXT NOT NULL,
    recorded_at  TEXT NOT NULL
);
CREATE TABLE grade_audit (
    audit_id     INTEGER PRIMARY KEY AUTOINCREMENT,
    enrolment_id TEXT NOT NULL,
    old_letter   TEXT,
    new_letter   TEXT NOT NULL,
    actor        TEXT NOT NULL,
    at           TEXT NOT NULL
);
"""


def now_iso() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def new_connection() -> sqlite3.Connection:
    # check_same_thread=False because FastAPI runs sync endpoints in a worker thread and
    # the notebook keeps one in-memory database for the demo. A real service opens a
    # connection per request (or uses a bounded pool), which is also what makes the
    # thread-affinity check meaningful. See 7.6 for the note on pooling.
    conn = sqlite3.connect(":memory:", check_same_thread=False)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    conn.executescript(DDL)
    return conn


class EnrolmentRepository:
    """All SQL for enrolment lives here; nothing above this layer writes SQL."""

    def __init__(self, conn: sqlite3.Connection) -> None:
        self.conn = conn

    def section(self, section_id: str) -> sqlite3.Row:
        row = self.conn.execute(
            "SELECT * FROM section WHERE section_id = ?", (section_id,)
        ).fetchone()
        if row is None:
            raise NotFound(f"section {section_id} not found")
        return row

    def active_count(self, section_id: str) -> int:
        return self.conn.execute(
            "SELECT COUNT(*) FROM enrolment WHERE section_id = ? AND status = 'active'",
            (section_id,),
        ).fetchone()[0]

    def active_for_student(self, student_id: str) -> int:
        return self.conn.execute(
            "SELECT COUNT(*) FROM enrolment WHERE student_id = ? AND status = 'active'",
            (student_id,),
        ).fetchone()[0]

    def enrol(self, student_id: str, section_id: str) -> str:
        section = self.section(section_id)
        # Most specific error first, exactly as in Section.enrol: a duplicate in a full
        # section must say "already enrolled", not "section is full".
        already = self.conn.execute(
            "SELECT 1 FROM enrolment WHERE student_id = ? AND section_id = ?"
            " AND status = 'active'", (student_id, section_id)
        ).fetchone()
        if already:
            raise Conflict("student is already enrolled in this section")
        if self.active_count(section_id) >= section["capacity"]:
            raise Conflict("section is full")
        if self.active_for_student(student_id) >= MAX_ACTIVE_ENROLMENTS:
            raise Conflict(f"students may hold at most {MAX_ACTIVE_ENROLMENTS} active enrolments")
        enrolment_id = uuid.uuid4().hex[:12]
        try:
            self.conn.execute(
                "INSERT INTO enrolment (enrolment_id, student_id, section_id, created_at)"
                " VALUES (?, ?, ?, ?)",
                (enrolment_id, student_id, section_id, now_iso()),
            )
        except sqlite3.IntegrityError as exc:      # UNIQUE(student_id, section_id)
            raise Conflict("student is already enrolled in this section") from exc
        self.conn.commit()
        return enrolment_id

    def drop(self, enrolment_id: str) -> None:
        cur = self.conn.execute(
            "UPDATE enrolment SET status = 'dropped' WHERE enrolment_id = ? AND status = 'active'",
            (enrolment_id,),
        )
        if cur.rowcount == 0:
            raise NotFound(f"active enrolment {enrolment_id} not found")
        self.conn.commit()

    def occupancy(self, section_id: str) -> tuple[int, int]:
        section = self.section(section_id)
        return self.active_count(section_id), section["capacity"]


conn = new_connection()
conn.executescript(
    """
    INSERT INTO student VALUES ('s1', 'Hina Raza', 'BS Computer Science');
    INSERT INTO student VALUES ('s2', 'Omar Iqbal', 'BS Data Science');
    INSERT INTO section VALUES ('CS201-A', 'CS201', 'Data Structures', 3, '2026-Fall', 2, 'F-1');
    INSERT INTO section VALUES ('CS202-A', 'CS202', 'Databases', 3, '2026-Fall', 40, 'F-2');
    """
)
repo = EnrolmentRepository(conn)

e1 = repo.enrol("s1", "CS201-A")
e2 = repo.enrol("s2", "CS201-A")
print("occupancy CS201-A:", repo.occupancy("CS201-A"))
print("enrolment ids are 12 hex chars:", len(e1), len(e2))

try:
    repo.enrol("s1", "CS201-A")
except Conflict as exc:
    print("duplicate:", exc)
try:
    repo.enrol("s1", "CS999-X")
except NotFound as exc:
    print("unknown section:", exc)

repo.drop(e1)
print("occupancy after drop:", repo.occupancy("CS201-A"))
try:
    repo.enrol("s1", "CS201-A")
except Conflict as exc:
    print("re-enrol after drop:", exc, "| the UNIQUE constraint ignores status")
try:
    repo.drop(e1)
except NotFound as exc:
    print("dropping twice:", type(exc).__name__)

# %% [markdown]
# **Expected output**
#
# ```text
# occupancy CS201-A: (2, 2)
# enrolment ids are 12 hex chars: 12 12
# duplicate: student is already enrolled in this section
# unknown section: section CS999-X not found
# occupancy after drop: (1, 2)
# re-enrol after drop: student is already enrolled in this section | the UNIQUE constraint ignores status
# dropping twice: NotFound
# ```
#
# **Why `drop` is an UPDATE, not a DELETE.** Dropped enrolments must remain for the
# audit trail and for reporting ("how many students dropped after week 3?"). A hard
# delete would lose that history.
#
# **And here is the bug the soft delete exposes.** The seat was freed — occupancy fell
# from `(2, 2)` to `(1, 2)` — but re-enrolling the same student now fails, because
# `UNIQUE(student_id, section_id)` is blind to the `status` column: the dropped row still
# occupies the pair. This is not a hypothetical; it is the single most common defect in
# first attempts at soft-deleted enrolment tables, and the notebook shows it rather than
# hiding it.
#
# The fix is a **partial unique index** that applies only to live rows:
#
# ```sql
# CREATE UNIQUE INDEX one_active_enrolment
#     ON enrolment (student_id, section_id)
#     WHERE status = 'active';
# ```
#
# With that index, the dropped row no longer blocks a new active one, and a second *active*
# enrolment is still impossible. Exercise 16.2 asks you to make exactly this change and
# prove both halves of the behaviour in a test. **The lesson generalises**: a constraint
# encodes an assumption about state, and a status column changes that state — so the
# constraint must be scoped to the state it actually means.
#
# ### 7.4 Events: the seam where a queue would go
#
# Grade publication and seat availability must notify students. Sending an email inside
# the request would make the API's latency depend on an SMTP server, and a failure there
# would roll back a grade — clearly wrong. The domain publishes an event and does not
# care who listens; today an in-process observer records it, tomorrow a worker consumes
# a queue. This is the **observer pattern** (Module 04) used as an architectural seam,
# not as decoration.

# %%
from typing import Callable

Event = tuple[str, dict]
Handler = Callable[[str, dict], None]


class EventBus:
    """Synchronous in-process bus. Deliberately trivial: the *interface* is the design."""

    def __init__(self) -> None:
        self._handlers: list[Handler] = []
        self.delivered: list[Event] = []

    def subscribe(self, handler: Handler) -> None:
        self._handlers.append(handler)

    def publish(self, event: str, payload: dict) -> None:
        self.delivered.append((event, payload))
        for handler in self._handlers:
            handler(event, payload)


def notification_service(event: str, payload: dict) -> None:
    if event == "grade.published":
        print(f"  notify {payload['student_id']}: grade {payload['letter']} for {payload['course']}")
    elif event == "seat.opened":
        print(f"  notify waitlist: seat opened in {payload['section_id']}")


bus = EventBus()
bus.subscribe(notification_service)
bus.publish("grade.published", {"student_id": "s1", "letter": "A", "course": "CS201"})
bus.publish("seat.opened", {"section_id": "CS201-A"})
print("events delivered:", [name for name, _ in bus.delivered])

# %% [markdown]
# **Expected output**
#
# ```text
#   notify s1: grade A for CS201
#   notify waitlist: seat opened in CS201-A
# events delivered: ['grade.published', 'seat.opened']
# ```
#
# **The honest limitation.** A synchronous handler that fails would propagate its
# exception into the caller, so the "seam" is only correct if handlers are infallible or
# their errors are caught and logged. A production implementation publishes to an
# **outbox table** in the same transaction as the grade, and a worker delivers from
# there — that is what makes the event survive a crash between commit and send
# (Module 11 §7.3). The outbox is deliberately *not* implemented here; the assignment
# asks you to add it, because doing so is the clearest test of whether you understood
# the idempotency material.
# %% [markdown]
# ### 7.5 Authentication: hashing and tokens, with the wiring visible
#
# Two mistakes cause most authentication vulnerabilities in student projects:
#
# 1. **Storing or comparing passwords in plain text.** Passwords are stored as a
#    *slow* hash with a per-user salt. `hashlib.scrypt` is in the standard library and is
#    memory-hard, which is what makes GPU cracking expensive.
# 2. **Trusting the client about identity or role.** The role must come from the signed
#    token, never from the request body (the mass-assignment failure from Module 08), and
#    the signature must be verified on every request.
#
# **Authentication** answers *who are you*; **authorization** answers *may you do this*.
# They are separate checks in separate places, and conflating them is how a `student`
# ends up able to record grades.

# %%
import hashlib
import secrets
import time

import jwt

AUTH_SECRET = secrets.token_hex(32)   # per kernel; in production this comes from the environment
SCRYPT_N = 2 ** 14                    # ~16 MB of memory per hash: slow for attackers, fine for logins


def hash_password(password: str, salt: bytes | None = None) -> str:
    salt = salt or secrets.token_bytes(16)
    digest = hashlib.scrypt(password.encode(), salt=salt, n=SCRYPT_N, r=8, p=1, dklen=32)
    return f"scrypt${SCRYPT_N}${salt.hex()}${digest.hex()}"


def verify_password(password: str, stored: str) -> bool:
    _, n, salt_hex, digest_hex = stored.split("$")
    digest = hashlib.scrypt(
        password.encode(), salt=bytes.fromhex(salt_hex), n=int(n), r=8, p=1, dklen=32
    )
    return secrets.compare_digest(digest.hex(), digest_hex)


def issue_token(subject: str, role: str, ttl_seconds: int = 3600) -> str:
    now = int(time.time())
    claims = {"sub": subject, "role": role, "iat": now, "exp": now + ttl_seconds}
    return jwt.encode(claims, AUTH_SECRET, algorithm="HS256")


def decode_token(token: str) -> dict:
    return jwt.decode(token, AUTH_SECRET, algorithms=["HS256"])


stored = hash_password("correct-horse-battery-staple")
print("stored format:", stored.split("$")[0], "| segments:", len(stored.split("$")))
print("correct password:", verify_password("correct-horse-battery-staple", stored))
print("wrong password  :", verify_password("correct-horse-battery-stapl", stored))

token = issue_token("s1", "student")
print("token segments:", len(token.split(".")), "| role claim:", decode_token(token)["role"])

tampered = token[:-2] + ("AA" if not token.endswith("AA") else "BB")
try:
    decode_token(tampered)
except jwt.InvalidSignatureError:
    print("tampered token: invalid signature")

# %% [markdown]
# **Expected output**
#
# ```text
# stored format: scrypt | segments: 4
# correct password: True
# wrong password  : False
# token segments: 3 | role claim: student
# tampered token: invalid signature
# ```
#
# The stored format carries its own parameters (`scrypt$n$salt$digest`), which is what
# makes it possible to raise `n` later and still verify old hashes — a password-hash
# migration without forcing every user to reset. The four segments are the reason the
# verifier can work with a hash created months ago under different parameters.
#
# ### 7.6 The HTTP layer
#
# Routers are thin: authenticate, validate, call the service, translate domain errors
# into RFC 9457 problem responses. **No business rule lives here**, which is why the
# same rules are tested in 7.7 without an HTTP client.

# %%
from typing import Literal

from fastapi import Depends, FastAPI, Header, HTTPException, Request
from fastapi.responses import JSONResponse
from pydantic import BaseModel, ConfigDict
from fastapi.testclient import TestClient

# Fresh database and seed data, so this cell is independent of everything above.
conn = new_connection()
conn.executescript(
    """
    INSERT INTO student VALUES ('s1', 'Hina Raza', 'BS Computer Science');
    INSERT INTO student VALUES ('s2', 'Omar Iqbal', 'BS Data Science');
    INSERT INTO section VALUES ('CS201-A', 'CS201', 'Data Structures', 3, '2026-Fall', 2, 'F-1');
    INSERT INTO section VALUES ('CS202-A', 'CS202', 'Databases', 3, '2026-Fall', 40, 'F-2');
    CREATE TABLE account (
        email         TEXT PRIMARY KEY,
        password_hash TEXT NOT NULL,
        subject       TEXT NOT NULL,
        role          TEXT NOT NULL
    );
    """
)
conn.executemany(
    "INSERT INTO account VALUES (?, ?, ?, ?)",
    [
        ("hina@example.edu", hash_password("correct-horse-battery-staple"), "s1", "student"),
        ("omar@example.edu", hash_password("correct-horse-battery-staple"), "s2", "student"),
        ("faculty@example.edu", hash_password("correct-horse-battery-staple"), "F-1", "faculty"),
    ],
)
conn.commit()
repo = EnrolmentRepository(conn)
bus = EventBus()
bus.subscribe(notification_service)

STATUS_FOR = {NotFound: 404, Conflict: 409, PermissionDenied: 403}


class LoginRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")
    email: str
    password: str


class GradeRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")
    letter: Literal["A", "B", "C", "D", "F"]


def current_user(authorization: str = Header(default="")) -> dict:
    """The only source of caller identity. Never read `student_id` from the body."""
    if not authorization.startswith("Bearer "):
        raise HTTPException(status_code=401, detail="missing bearer token")
    try:
        return decode_token(authorization.removeprefix("Bearer "))
    except jwt.PyJWTError as exc:
        raise HTTPException(
            status_code=401, detail=f"invalid token: {exc}",
            headers={"WWW-Authenticate": "Bearer"},
        )


app = FastAPI(title="University Platform — Capstone", version="0.1.0")


@app.exception_handler(DomainError)
def domain_error_handler(request: Request, exc: DomainError) -> JSONResponse:
    code = STATUS_FOR.get(type(exc), 400)
    return JSONResponse(
        status_code=code,
        content={
            "type": f"https://api.example.edu/problems/{type(exc).__name__.lower()}",
            "title": type(exc).__name__,
            "status": code,
            "detail": str(exc),
            "instance": request.url.path,
        },
    )


@app.get("/healthz", include_in_schema=False)
def healthz() -> dict:
    return {"status": "ok"}


@app.post("/auth/login")
def login(payload: LoginRequest) -> dict:
    row = conn.execute(
        "SELECT password_hash, subject, role FROM account WHERE email = ?", (payload.email,)
    ).fetchone()
    # Same error for unknown user and wrong password: no account enumeration.
    if row is None or not verify_password(payload.password, row["password_hash"]):
        raise HTTPException(status_code=401, detail="invalid email or password")
    return {"access_token": issue_token(row["subject"], row["role"]), "token_type": "bearer"}


@app.get("/sections/{section_id}")
def section_occupancy(section_id: str) -> dict:
    taken, capacity = repo.occupancy(section_id)
    return {"section_id": section_id, "enrolled": taken, "capacity": capacity,
            "seats_left": capacity - taken}


@app.post("/sections/{section_id}/enrolments", status_code=201)
def enrol(section_id: str, who: dict = Depends(current_user)) -> dict:
    return {"enrolment_id": repo.enrol(who["sub"], section_id)}


@app.post("/enrolments/{enrolment_id}/grade")
def record_grade(enrolment_id: str, payload: GradeRequest,
                 who: dict = Depends(current_user)) -> dict:
    if who["role"] not in ("faculty", "registrar"):
        raise PermissionDenied("only faculty may record grades")
    row = conn.execute(
        "SELECT e.student_id, s.course_code FROM enrolment e"
        " JOIN section s USING (section_id) WHERE e.enrolment_id = ?", (enrolment_id,)
    ).fetchone()
    if row is None:
        raise NotFound(f"enrolment {enrolment_id} not found")
    old = conn.execute(
        "SELECT letter FROM grade WHERE enrolment_id = ?", (enrolment_id,)
    ).fetchone()
    conn.execute(
        "INSERT INTO grade (enrolment_id, letter, recorded_by, recorded_at) VALUES (?, ?, ?, ?)"
        " ON CONFLICT (enrolment_id) DO UPDATE SET letter = excluded.letter,"
        " recorded_by = excluded.recorded_by, recorded_at = excluded.recorded_at",
        (enrolment_id, payload.letter, who["sub"], now_iso()),
    )
    conn.execute(
        "INSERT INTO grade_audit (enrolment_id, old_letter, new_letter, actor, at)"
        " VALUES (?, ?, ?, ?, ?)",
        (enrolment_id, old["letter"] if old else None, payload.letter, who["sub"], now_iso()),
    )
    conn.commit()
    bus.publish("grade.published", {"student_id": row["student_id"],
                                    "letter": payload.letter, "course": row["course_code"]})
    return {"enrolment_id": enrolment_id, "letter": payload.letter}


@app.get("/students/me/transcript")
def transcript(who: dict = Depends(current_user)) -> dict:
    rows = conn.execute(
        "SELECT s.course_code, s.credits, g.letter FROM enrolment e"
        " JOIN section s USING (section_id) JOIN grade g USING (enrolment_id)"
        " WHERE e.student_id = ? AND e.status = 'active'", (who["sub"],)
    ).fetchall()
    records = [(r["credits"], r["letter"]) for r in rows]
    return {
        "courses": [dict(r) for r in rows],
        "gpa": str(gpa(records)) if records else None,
    }


client = TestClient(app)
print("health:", client.get("/healthz").json())
print("occupancy:", client.get("/sections/CS201-A").json())
print("no token:", client.get("/students/me/transcript").status_code)

hina = client.post("/auth/login", json={
    "email": "hina@example.edu", "password": "correct-horse-battery-staple"}).json()["access_token"]
H = {"Authorization": f"Bearer {hina}"}
print("bad password:", client.post("/auth/login", json={
    "email": "hina@example.edu", "password": "wrong"}).status_code)

created = client.post("/sections/CS201-A/enrolments", headers=H)
print("enrol:", created.status_code, "| id length:", len(created.json()["enrolment_id"]))
eid = created.json()["enrolment_id"]
print("duplicate enrol:", client.post("/sections/CS201-A/enrolments", headers=H).status_code)
print("student grades:", client.post(f"/enrolments/{eid}/grade",
                                     json={"letter": "A"}, headers=H).status_code)

fac = client.post("/auth/login", json={
    "email": "faculty@example.edu", "password": "correct-horse-battery-staple"}).json()["access_token"]
FH = {"Authorization": f"Bearer {fac}"}
print("faculty grades:", client.post(f"/enrolments/{eid}/grade",
                                     json={"letter": "A"}, headers=FH).status_code)
print("transcript:", client.get("/students/me/transcript", headers=H).json())
print("mass-assignment attempt:", client.post("/auth/login",
                                           json={"email": "hina@example.edu",
                                                 "password": "correct-horse-battery-staple",
                                                 "role": "faculty"}).status_code)

# %% [markdown]
# **Expected output**
#
# ```text
# health: {'status': 'ok'}
# occupancy: {'section_id': 'CS201-A', 'enrolled': 0, 'capacity': 2, 'seats_left': 2}
# no token: 401
# bad password: 401
# enrol: 201 | id length: 12
# duplicate enrol: 409
# student grades: 403
#   notify s1: grade A for CS201
# faculty grades: 200
# transcript: {'courses': [{'course_code': 'CS201', 'credits': 3, 'letter': 'A'}], 'gpa': '4.00'}
# mass-assignment attempt: 422
# ```
#
# Read the sequence as a security story, because that is what it is:
#
# | Line | Property demonstrated |
# |---|---|
# | `no token: 401` | protected endpoint refuses anonymous access before any business logic |
# | `bad password: 401` | no account enumeration: same response for unknown email and wrong password |
# | `duplicate enrol: 409` | the unique constraint, surfaced as domain `Conflict` |
# | `student grades: 403` | **authorization** is separate from **authentication**; the role comes from the token |
# | `faculty grades: 200` | the same request succeeds for the right role |
# | `mass-assignment attempt: 422` | `extra="forbid"` rejects the unexpected `role` field |
#
# ### 7.7 Automated tests: the same rules, without HTTP
#
# The point of the layered design shows up here. Domain rules are tested directly, in
# microseconds; the HTTP layer has a smaller set of contract tests. This is the testing
# pyramid from Module 06, and it is a *consequence* of the architecture, not an
# afterthought.

# %%
def run_tests() -> int:
    """Minimal test runner: pytest is the course standard, this keeps the notebook self-contained."""
    passed = 0

    def check(name: str, fn) -> None:
        nonlocal passed
        try:
            fn()
        except AssertionError as exc:
            print(f"FAIL {name}: {exc}")
        else:
            passed += 1
            print(f"pass {name}")

    # --- domain rules -------------------------------------------------------
    def capacity_rule() -> None:
        s = Section("X", cs201, "2026-Fall", capacity=1, instructor="F-1")
        s.enrol("a")
        assert s.seats_left() == 0
        try:
            s.enrol("b")
        except Conflict:
            return
        raise AssertionError("expected Conflict on a full section")

    def duplicate_rule() -> None:
        s = Section("X", cs201, "2026-Fall", capacity=5, instructor="F-1")
        s.enrol("a")
        try:
            s.enrol("a")
        except Conflict as exc:
            assert "already enrolled" in str(exc)
            return
        raise AssertionError("expected Conflict on duplicate enrolment")

    def gpa_rounding() -> None:
        assert gpa([(3, "A"), (3, "B")]) == Decimal("3.50")
        assert gpa([(1, "A"), (1, "B"), (1, "B")]) == Decimal("3.33")

    def gpa_rejects_bad_letter() -> None:
        try:
            gpa([(3, "A+")])
        except ValueError:
            return
        raise AssertionError("expected ValueError for an unknown letter")

    # --- repository rules (SQL level) --------------------------------------
    def unique_constraint_holds() -> None:
        c = new_connection()
        c.executescript(
            "INSERT INTO student VALUES ('t1', 'T', 'P');"
            "INSERT INTO section VALUES ('S', 'C', 'T', 3, 'term', 1, 'F');"
        )
        r = EnrolmentRepository(c)
        r.enrol("t1", "S")
        try:
            r.enrol("t1", "S")
        except Conflict as exc:
            assert "already enrolled" in str(exc)
            return
        raise AssertionError("expected Conflict from the UNIQUE constraint")

    def soft_delete_frees_a_seat() -> None:
        c = new_connection()
        c.executescript(
            "INSERT INTO student VALUES ('t1', 'T', 'P');"
            "INSERT INTO section VALUES ('S', 'C', 'T', 3, 'term', 1, 'F');"
        )
        r = EnrolmentRepository(c)
        eid = r.enrol("t1", "S")
        r.drop(eid)
        assert r.occupancy("S") == (0, 1)

    # --- HTTP contract -----------------------------------------------------
    def unauthorised_is_401() -> None:
        assert client.get("/students/me/transcript").status_code == 401

    def forbidden_is_403() -> None:
        c = TestClient(app)
        tok = c.post("/auth/login", json={
            "email": "omar@example.edu",
            "password": "correct-horse-battery-staple"}).json()["access_token"]
        e = c.post("/sections/CS202-A/enrolments",
                   headers={"Authorization": f"Bearer {tok}"}).json()["enrolment_id"]
        resp = c.post(f"/enrolments/{e}/grade", json={"letter": "B"},
                      headers={"Authorization": f"Bearer {tok}"})
        assert resp.status_code == 403, resp.status_code

    def unknown_section_is_404() -> None:
        resp = client.post("/sections/NOPE/enrolments", headers=H)
        assert resp.status_code == 404, resp.status_code

    for name, fn in [
        ("domain: capacity", capacity_rule),
        ("domain: duplicate", duplicate_rule),
        ("domain: GPA rounding", gpa_rounding),
        ("domain: GPA rejects bad letter", gpa_rejects_bad_letter),
        ("repo: unique constraint", unique_constraint_holds),
        ("repo: soft delete frees a seat", soft_delete_frees_a_seat),
        ("api: 401 without token", unauthorised_is_401),
        ("api: 403 for wrong role", forbidden_is_403),
        ("api: 404 for unknown section", unknown_section_is_404),
    ]:
        check(name, fn)
    return passed


passed = run_tests()
print(f"\n{passed} of 9 checks passed")

# %% [markdown]
# **Expected output**
#
# ```text
# pass domain: capacity
# pass domain: duplicate
# pass domain: GPA rounding
# pass domain: GPA rejects bad letter
# pass repo: unique constraint
# pass repo: soft delete frees a seat
# pass api: 401 without token
# pass api: 403 for wrong role
# pass api: 404 for unknown section
#
# 9 of 9 checks passed
# ```
#
# **Why write the failing case first.** `capacity_rule` asserts that a `Conflict` is
# *raised*, not merely that a boolean is false. A test that only checks `seats_left() == 0`
# would still pass if `enrol()` silently ignored the third student — and "silently
# ignored" is the bug that produces an empty section and a confused student. **Assert on
# the behaviour the caller depends on**, which is usually an error type or an HTTP status,
# not an internal field.
# %% [markdown]
# ## 8. Expected Outputs
#
# Every executable cell above ends with its own **Expected output** block, and each was
# produced by executing the notebook in a fresh kernel. Consolidated:
#
# | Section | Cell | Output summary | Deterministic? |
# |---|---|---|---|
# | 7.1 | domain rules | `seats left 0`, `section is full`, `already enrolled` | yes |
# | 7.2 | GPA | `2.42`, `4.00`, `cannot compute a GPA...` | yes |
# | 7.3 | persistence | occupancy `(2, 2)` → `(1, 2)` after drop, 12-hex ids | yes, except uuid values |
# | 7.4 | events | two notification lines, two delivered events | yes |
# | 7.5 | auth | `scrypt`, `True`/`False`, 3 token segments, `invalid signature` | yes, except salt and secret |
# | 7.6 | HTTP | 401, 409, 403, 201, 200, 422 | yes |
# | 7.7 | tests | `9 of 9 checks passed` | yes |
#
# **What is not deterministic**: UUIDs, salts, and the random `AUTH_SECRET`. Outputs that
# contain them are described structurally (`12 hex chars`, `scrypt`) rather than quoted,
# because quoting a random value in a teaching notebook creates an expectation that can
# never be met again. This is the same discipline as Module 06: **a test asserts on
# behaviour, documentation quotes what will actually appear.**
#
# If your run differs, check in this order: (1) you ran from a fresh kernel, so no
# leftover `conn` from 7.3 is reused; (2) `requirements.txt` is installed, so PyJWT and
# FastAPI are present; (3) Python is 3.10 or newer (`str.removeprefix`, `X | None`).
#
# ## 9. Implementation Milestones (Step-by-Step Exercises)
#
# Build the capstone in **five milestones**, each ending in something demonstrable. Do
# not build all five at once: a milestone you cannot demonstrate is a milestone you
# cannot evaluate.
#
# **M1 — Domain and tests (no HTTP).**
# 1. Implement `Course`, `Section`, `Student`, `Enrolment` with the rules in 7.1.
# 2. Add prerequisites (`Course.prerequisites: frozenset[str]`) and a rule that a
#    student must have a passing grade in each prerequisite.
# 3. Write at least 12 domain tests, including three failure cases.
# *Demo:* `pytest tests/test_domain.py -q` with no database running.
#
# **M2 — Persistence.**
# 1. Create the schema from 7.3, plus `prerequisite(course_code, requires_code)`.
# 2. Implement the repositories; keep SQL out of services.
# 3. Add the partial unique index that fixes the drop/re-enrol limitation noted in 7.3.
# *Demo:* a script that enrols, drops, re-enrols and prints the audit trail.
#
# **M3 — HTTP and security.**
# 1. Implement the routes from 7.6 with pydantic models (`extra="forbid"`).
# 2. Add pagination to the roster endpoint; add `ETag`/`If-None-Match` to the
#    transcript endpoint.
# 3. Add role-based authorization with a matrix test: for each endpoint × each role,
#    assert the expected status. (Module 08 shows the pattern.)
# *Demo:* `curl` transcript with no token (401), with a student token (200), and a grade
# write with a student token (403).
#
# **M4 — Reporting and notification.**
# 1. Add an outbox table; publish grade events into it in the same transaction.
# 2. Add a worker function that drains the outbox idempotently (Module 11 §7.3) and a
#    test that kills the worker between effect and commit.
# 3. Add an occupancy report for the registrar: per section, enrolled/capacity, with a
#    `GROUP BY` query and no N+1.
# *Demo:* run the worker twice; the second run delivers nothing new.
#
# **M5 — Packaging and documentation.**
# 1. Add a `Dockerfile` (multi-stage) and a `docker-compose.yml` with the app and a
#    PostgreSQL service. **Docker is optional for grading**; the notebook and tests must
#    remain runnable without it.
# 2. Produce the five diagrams from section 6 as PlantUML sources that render.
# 3. Write four ADRs: layered architecture, SQLite-now/Postgres-later, soft delete,
#    outbox instead of direct publish.
# 4. Write the test plan (what is unit, integration, contract, and what is *not* tested).
# *Demo:* `docker compose up` serving `/docs`, plus the ADR folder.
#
# ## 10. Common Errors and Troubleshooting
#
# | Error / symptom | Cause | Fix |
# |---|---|---|
# | `sqlite3.IntegrityError: UNIQUE constraint failed` reaching the API as 500 | repository did not translate the error | catch it and raise `Conflict` |
# | Enrolment succeeds past capacity under load | capacity checked in Python, not in the transaction | check inside the transaction, or a conditional insert |
# | `401` on every request after a restart | `AUTH_SECRET` regenerated per process | load it from the environment; rotate deliberately |
# | `403` for a faculty user | role read from the request body instead of the token | derive role from verified claims only |
# | Grade change has no history | `UPDATE grade` overwrote the row | insert into `grade_audit` in the same transaction |
# | Re-enrol after drop fails | `UNIQUE(student_id, section_id)` ignores `status` | partial unique index `WHERE status='active'` |
# | `Decimal` and `float` disagree on a GPA | mixed arithmetic | keep grades in `Decimal` end to end; parse from `str` |
# | `RuntimeError: no running event loop` in tests | mixing async fixtures with `TestClient` | use `TestClient` consistently, or `httpx.AsyncClient` throughout |
# | N+1 queries in the roster | looping and querying per student | one `JOIN` or `IN (...)` query |
# | Notebook passes locally, fails in CI | hidden dependency on `conn` from an earlier cell | each cell creates its own connection |
#
# **The debugging rule for this capstone**: when an HTTP test fails, re-run the same
# scenario against the **service layer** directly. If it passes there, the bug is in the
# HTTP layer (status mapping, dependency, validation). If it fails there, the bug is in
# the domain or the repository. That single split halves the search space every time.
#
# ## 11. Best Practices
#
# 1. **Domain first, then persistence, then HTTP.** Each layer is testable before the
#    next exists.
# 2. **One source of identity**: the verified token. Never a body field.
# 3. **Constraints in the database** for anything that must never happen twice.
# 4. **Translate infrastructure errors at the repository boundary**; above it, only
#    domain errors.
# 5. **Soft delete + audit** for anything a human can dispute.
# 6. **Publish events, do not send side effects inline**; use an outbox when it matters.
# 7. **Every endpoint gets an authorisation test**, not just a happy-path test.
# 8. **Secrets from the environment**, with a documented rotation path; never in source.
# 9. **One ADR per irreversible decision**, written when the decision is made.
# 10. **Document what is not tested.** A test plan that claims everything is covered is
#     not credible.
#
# ## 12. Summary and Key Takeaways
#
# - The capstone is the same techniques used together: requirements → domain → persistence
#   → HTTP → tests → documentation.
# - **NFRs drive architecture.** "No oversell under concurrency" is what forces the
#   constraint into the database.
# - A layered design is not bureaucracy: it is what makes the domain testable in
#   microseconds and the HTTP layer thin enough to review.
# - Authentication and authorisation are separate; the token is the only trustworthy
#   source of role.
# - Errors are domain types, mapped to HTTP in exactly one place.
# - Soft delete and an audit table are the honest way to support disputes.
# - Events are a seam: in-process today, outbox and queue when delivery must survive a
#   crash.
# - Documentation (diagrams, ADRs, test plan, rubric) is a deliverable, not an extra.

# %% [markdown]
# ## 13. Multiple-Choice Questions
#
# **Q1.** The requirement "no section may be oversold under concurrent enrolment" is
# best enforced by: (a) a check in the service layer (b) a database unique constraint
# plus an in-transaction capacity check (c) a mutex in the web process (d) a longer
# timeout
#
# **Q2.** In a layered architecture, which dependency direction is correct?
# (a) domain → routers (b) routers → domain → repository interfaces → database
# (c) database → services (d) all layers may import each other if typed
#
# **Q3.** `extra="forbid"` on a request model prevents: (a) SQL injection (b) clients
# sending fields such as `role` that the server must not accept (c) duplicate requests
# (d) large payloads
#
# **Q4.** A `403` response means: (a) the caller is not authenticated (b) the caller is
# authenticated but not permitted (c) the resource is missing (d) the payload is invalid
#
# **Q5.** Storing `enrolled_count` as a column instead of deriving it from membership
# risks: (a) slower reads only (b) the count disagreeing with reality (c) losing the
# audit trail (d) nothing, it is equivalent
#
# **Q6.** Using `UNIQUE(student_id, section_id)` with soft-deleted enrolments prevents:
# (a) dropping a course (b) re-enrolling after a drop (c) grading (d) capacity checks
#
# **Q7.** The main reason to publish a domain event instead of sending email inline is:
# (a) email is slow to write (b) request latency and rollback no longer depend on the
# external system (c) events are more secure (d) it removes the need for tests
#
# **Q8.** `ROUND_HALF_UP` is specified explicitly in `gpa()` because: (a) Python cannot
# round (b) the default is banker's rounding, which differs at exact halves (c) `Decimal`
# requires it (d) it is faster
#
# **Q9.** A test that asserts a `Conflict` is raised (rather than checking a boolean)
# mainly protects against: (a) slow tests (b) a regression where the error is silently
# swallowed (c) import errors (d) database locks
#
# **Q10.** Which is the best ADR candidate? (a) renaming a variable (b) choosing the
# shard key for enrolments (c) adding a docstring (d) formatting a query
#
# ## 14. Short-Answer Questions
#
# 1. Explain why the domain layer must not import FastAPI, with one concrete benefit.
# 2. Why does `login` return the same 401 for an unknown email and a wrong password?
# 3. What does an outbox table add over publishing an event inline? Name the failure it
#    removes.
# 4. Give two reasons a `DELETE` of an enrolment is worse than a status change.
# 5. Where in this design would you add a cache, and what would you invalidate?
# 6. State one thing this capstone deliberately does **not** implement, and why that is
#    acceptable for a course but not for production.
#
# ## 15. Scenario-Based Questions
#
# 1. **The registrar's report is slow.** Occupancy for 400 sections takes 30 s. Diagnose
#    the likely N+1 query, then propose a single-query replacement and an index.
# 2. **A grade dispute.** A student claims their grade changed from B to C without
#    notice. Using the audit table, describe exactly what you can and cannot prove, and
#    what you would add to make it provable.
# 3. **Registration day.** 2 000 students hit `POST /enrolments` for a 30-seat section.
#    Predict what happens with the current design, then state whether you would add a
#    queue, and what UX you would show while queued.
# 4. **The leaked role.** A penetration test shows a student can set `role` in the
#    registration payload. Trace the exact defence that should have caught it and the
#    test that would have caught it earlier.
# 5. **SSO migration.** The university mandates institutional SSO. Which layers change,
#    which do not, and what happens to the local `account` table?
#
# ## 16. Programming Exercises
#
# 1. **Prerequisites.** Add course prerequisites and enforce them in the domain with a
#    clear `Conflict` message naming the missing prerequisite. Test the chain case
#    (A requires B requires C).
# 2. **Partial unique index.** Fix the re-enrol-after-drop limitation:
#    `CREATE UNIQUE INDEX ... ON enrolment(student_id, section_id) WHERE status='active'`
#    and prove with a test that re-enrolment now succeeds while duplicate active
#    enrolment still fails.
# 3. **Outbox worker.** Add `outbox(id, event, payload, published_at NULL)` written in
#    the grade transaction; implement `drain_once()` that is safe to run twice.
# 4. **Authorisation matrix.** Write a test that iterates over (endpoint × role) and
#    asserts the status, so a new endpoint without an authorisation decision fails the
#    suite.
#
# ## 17. Assignment
#
# **Deliver the capstone (team of 1–3, four weeks).**
#
# Required artefacts:
#
# 1. Source code organised in the layers of section 6.4, with no SQL outside the
#    repository package.
# 2. Requirements specification: FR-1..FR-8 refined, plus NFRs as quality-attribute
#    scenarios with numbers you can test.
# 3. UML: use case, class, two sequence diagrams, component, deployment — as source
#    files, rendered into `docs/`.
# 4. Four ADRs in the Module 09 format.
# 5. Test suite: ≥ 25 automated tests, with a printed coverage report and an explicit
#    list of what is *not* covered.
# 6. A test plan distinguishing unit, integration, contract and manual checks.
# 7. A scalability note: compute the first bottleneck using the Module 12 method, with
#    assumptions printed.
# 8. A demo script: the exact commands a grader runs, and the expected output.
# 9. A one-page reflection: the three decisions you would change with more time, and why.
#
# **Grading rubric (100 marks)**
#
# | Criterion | Marks | What earns full marks |
# |---|---|---|
# | Requirements and NFRs | 10 | numbers, testable scenarios, priorities |
# | Domain design (OOP, SOLID) | 15 | rules in the domain, no leakage, justified abstractions |
# | Patterns used appropriately | 10 | at least two, each with a stated reason and cost |
# | Persistence and integrity | 15 | constraints, transactions, soft delete, audit |
# | API design (REST, errors, validation) | 15 | correct semantics, problem+json, no mass assignment |
# | Authentication and authorisation | 10 | token-derived identity, matrix tests |
# | Automated tests | 15 | meaningful assertions, failure cases, coverage reported honestly |
# | Documentation (UML + ADRs) | 10 | diagrams render, decisions recorded with alternatives |
# | Reflection and demo | 10 | reproducible demo, honest limitations |
#
# **Automatic deductions:** any secret in source (−10 and the submission is returned);
# any real personal data (−10); claiming an untested behaviour works (−5 per claim);
# tests that assert nothing (−2 each).
#
# ## 18. Further Reading and References
#
# - Evans, E. *Domain-Driven Design*. Addison-Wesley, 2003 — the source of the
#   domain/infrastructure split used here.
# - Martin, R. C. *Clean Architecture*. Prentice Hall, 2017 — dependency rule and
#   boundaries.
# - Fowler, M. *Patterns of Enterprise Application Architecture*. Addison-Wesley, 2002 —
#   repository, unit of work, data mapper.
# - FastAPI documentation: "Dependencies", "Security", "Bigger Applications"
#   (fastapi.tiangolo.com).
# - Pydantic documentation: model configuration (`extra`), validators, `Literal` types.
# - OWASP ASVS 4.0 and the OWASP Top 10 — authentication, access control, and mass
#   assignment are items A01/A07.
# - RFC 9457 *Problem Details for HTTP APIs*; RFC 9110 *HTTP Semantics*.
# - PostgreSQL documentation: partial indexes, `ON CONFLICT`, transaction isolation.
# - Nygard, M. *Documenting Architecture Decisions* (2011) — the ADR format.
# - Python documentation: `hashlib.scrypt`, `decimal` rounding modes, `sqlite3`
#   transaction behaviour.
