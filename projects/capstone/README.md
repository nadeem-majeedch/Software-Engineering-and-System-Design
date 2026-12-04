# Capstone — University Management and Learning Platform

The assessed project for Module 13. This directory contains the brief and a runnable reference
subset; your submission extends it.

## 1. Problem statement

A faculty runs enrolment, grading and reporting on spreadsheets. Staff need a system that records
students, courses and sections; enforces enrolment rules; records grades with an audit trail; and
answers questions such as "how full is this section?" and "what is this student's GPA?" — without
requiring new infrastructure the faculty cannot operate.

## 2. Requirements

### Functional (must)

| ID | Requirement |
|---|---|
| FR-1 | Register and authenticate students and faculty |
| FR-2 | Create and list courses and sections with capacity and instructor |
| FR-3 | Enrol the authenticated student in a section, rejecting duplicates and full sections |
| FR-4 | Drop an enrolment, retaining it for audit |
| FR-5 | Record a grade (faculty only) with actor, timestamp, old and new value |
| FR-6 | Return a transcript with a credit-weighted GPA |
| FR-7 | Report section occupancy to staff |

### Non-functional

| ID | Scenario | Measure |
|---|---|---|
| NFR-1 | 2 000 students enrol during registration week | p95 ≤ 400 ms; no oversell |
| NFR-2 | An unauthorised caller attempts a grade write | 403, refused before any write |
| NFR-3 | A grade is disputed | every change attributable to actor and time |
| NFR-4 | A new developer runs the system | one command, no cloud account, < 5 min |
| NFR-5 | A section is inspected by staff | count consistent with enrolments at all times |

## 3. Architecture

```mermaid
flowchart LR
    C[Client] --> LB[TLS / reverse proxy]
    LB --> API[FastAPI routers]
    API --> AUTH[JWT + scrypt]
    API --> SVC[Domain services]
    SVC --> REPO[Repositories]
    REPO --> DB[(SQLite dev / PostgreSQL prod)]
    SVC --> AUD[(grade_audit)]
```

Dependencies point inwards: routers → services → repository interfaces → database. The domain has
no FastAPI or SQL imports, so its rules are tested in microseconds. That layering is what a
submission must implement; the runnable reference in `app.py` is a single module so the rules
fit in one readable file (see the scope note in ADR-001).

**Key decisions** (full ADRs in `docs/adr/`):

1. layered structure with a framework-free domain;
2. capacity enforced by a database constraint inside the transaction;
3. soft delete plus a **partial** unique index so a dropped enrolment can be repeated;
4. an outbox table planned for notifications, because publishing inside the request would couple
   grade recording to an SMTP server.

## 4. Data model

| Table | Key columns | Notes |
|---|---|---|
| `account` | `email` PK, `subject` UNIQUE, `role` CHECK | credentials stored as a salted scrypt hash |
| `section` | `section_id` PK, `capacity` > 0, `credits` > 0 | capacity enforced by a conditional `INSERT ... SELECT` |
| `enrolment` | `enrolment_id` PK, `(student_id, section_id)` UNIQUE on active rows, `status` | soft delete via `status` |
| `grade` | `enrolment_id` PK, `letter`, `recorded_by`, `recorded_at` | one grade per enrolment |
| `grade_audit` | `audit_id` PK, `old_letter`, `new_letter`, `actor`, `at` | append-only |

## 5. Milestones

| # | Milestone | Demo |
|---|---|---|
| M1 | Domain + tests, no HTTP | `pytest tests/domain -q` passes in < 1 s |
| M2 | Persistence with constraints and audit | enrol → drop → re-enrol script prints the audit trail |
| M3 | API with auth and authorisation matrix | 401/403/409/422 shown by the matrix test |
| M4 | Outbox + notification worker | run the worker twice; the second delivers nothing |
| M5 | Packaging, diagrams, ADRs, test plan | `DEMO.md` runs end to end |

## 6. Deliverables

- Source in the layers above; no SQL outside `repositories/`.
- Requirements (this file, refined), 5 NFR scenarios with measures.
- UML: use case, class, two sequences, component, deployment — as source files.
- 4 ADRs, each with alternatives and a negative consequence.
- ≥ 25 automated tests, coverage reported, gaps named.
- Test plan distinguishing unit, integration, contract and manual checks.
- Scalability note: first bottleneck computed at 2 000 concurrent students.
- `DEMO.md` with exact commands and expected output.
- One-page reflection: three decisions you would change.

## 7. What the reference does not do

Be explicit about this in your submission; claiming more than you built loses marks:

- no outbox (planned in M4);
- no prerequisite enforcement;
- no pagination on the roster;
- no token revocation or refresh;
- SQLite only, no migrations tool;
- notifications are an in-process observer, not a queue.
