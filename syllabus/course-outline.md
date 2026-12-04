# Course Outline

## Course identity

| Field | Value |
|---|---|
| Title | Software Engineering and System Design |
| Code | SE (institution-specific code varies) |
| Credit hours | 3 (approximately 42 contact hours + 8 lab hours) |
| Prerequisites | Introduction to Programming (Python); basic data structures |
| Delivery | Lecture + supervised lab; designed for self-study as well |
| Assessment | Continuous 60 %, final examination 20 %, capstone 20 % |

## Course description

A project-based study of how professional software is specified, designed, implemented,
tested, documented and operated. The course begins with the software lifecycle,
requirements engineering and quality attributes; develops object-oriented design, SOLID
principles, design patterns and UML modelling; teaches testing at unit, integration and
system level; builds REST APIs with FastAPI, persistence and authentication; and finishes
with software architecture, microservices, distributed-systems fundamentals and
quantitative system design. A capstone project integrates the whole.

## Module sequence

| Part | Modules | Focus | Why this order |
|---|---|---|---|
| I. Foundations | 01 | Lifecycle, requirements, quality, ethics | Establishes vocabulary and *what* must be built |
| II. Design | 02–05 | OOP, SOLID, patterns, UML | Teaches *how* to structure code and models before testing it |
| III. Quality | 06 | Testing and QA | Makes design claims checkable; motivates testability |
| IV. Implementation | 07–08 | REST, FastAPI, persistence, auth | Applies design to a real deliverable |
| V. Structure at scale | 09–10 | Architecture, microservices | Explains how systems are composed and the cost of distribution |
| VI. Operation | 11–12 | Distributed systems, system design, scalability | Teaches failure, consistency, and quantitative design |
| VII. Integration | 13 | Capstone | Requires every prior skill in one artefact |

## Weekly topics (14-week semester)

| Week | Topic | Module | Deliverable |
|---|---|---|---|
| 1 | Software engineering, SDLC models, agile, DevOps | 01 | Problem statement |
| 2 | Requirements, NFRs, feasibility, project planning | 01 | Requirements specification |
| 3 | OOP, encapsulation, inheritance, composition, coupling | 02 | Design exercise |
| 4 | SOLID, clean code, refactoring, code smells | 03 | Refactoring report |
| 5 | Creational and structural patterns | 04 | Pattern catalogue |
| 6 | Behavioural patterns, pattern selection | 04 | Assignment 1 |
| 7 | UML structural and behavioural modelling | 05 | Model package |
| 8 | Testing fundamentals, TDD, coverage | 06 | Test suite |
| 9 | HTTP, REST, API design, versioning, security | 07 | API specification |
| 10 | FastAPI, validation, auth, persistence | 08 | Student API |
| 11 | Architecture styles, clean/hexagonal, ADRs | 09 | ADR set |
| 12 | Microservices, decomposition, sagas, resilience | 10 | Service design |
| 13 | Distributed systems: CAP, consistency, quorums | 11 | Simulation report |
| 14 | System design, capacity, scaling, reliability | 12 | Design document |
| 15 | Capstone demonstration and defence | 13 | Capstone |

Weeks 1–15 assume one three-hour block per week; a 12-week variant merges weeks 5–6 and
11–12 and shortens the capstone to three weeks.

## Teaching approach

- **Notebook-led lectures.** Every concept is demonstrated by executable code with real
  output; students run the notebook during the lecture rather than watching slides.
- **Lab-first practice.** Each module has a lab with starter code, expected results and
  assessment criteria.
- **Written trade-offs.** Assignments require justification, not just implementation. A
  solution that names a pattern without explaining its cost earns partial marks.
- **Incremental capstone.** Five milestones, each demonstrable, so feedback arrives before
  the final submission.

## Materials

All materials are in this repository: notebooks (`notebooks/`), labs, assignments,
quizzes, assessments, reference documents (`docs/`), diagrams (`diagrams/`), worked
examples (`examples/`) and the capstone kit (`projects/capstone/`).

## Policies

- **Late work:** 10 % per day, to a maximum of three days, except for the capstone, which
  is not accepted late without prior approval.
- **Collaboration:** discussion and peer review are encouraged; submitted code must be
  written by the submitting student or team. Cite any code or idea taken from elsewhere.
- **Academic integrity:** plagiarism, fabricated test results, or claiming untested
  behaviour works are integrity violations. See `CODE_OF_CONDUCT.md`.
- **Accessibility:** all material is text-first, screen-reader compatible, and runs
  without paid tools. Report barriers to the instructor.
