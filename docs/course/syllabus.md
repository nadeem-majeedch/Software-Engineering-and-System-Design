# Syllabus summary

The authoritative documents are in `syllabus/`:

| File | Contains |
|---|---|
| `syllabus/course-outline.md` | description, prerequisites, CLOs, weekly topics, policies |
| `syllabus/course-schedule.md` | 14-week plan with readings and deadlines |
| `syllabus/learning-outcomes.md` | CLOs mapped to Bloom levels and assessment |
| `syllabus/assessment-plan.md` | instruments, weights, deadlines, late policy, feedback |
| `syllabus/curriculum-map.md` | topic ↔ module ↔ CLO ↔ assessment traceability |

This page summarises them so the site is usable on its own.

## Course identity

| Field | Value |
|---|---|
| Title | Software Engineering and System Design |
| Level | Undergraduate, third year (adaptable to a master's conversion course) |
| Credits | 3 |
| Contact | 3 hours: 90-minute lecture + 90-minute lab, 14 weeks |
| Independent study | 6 hours per week |
| Prerequisites | Programming in one language (Python assumed); basic data structures |

## Intended learning outcomes

On completion a student can:

1. **CLO1** — Elicit, write and prioritise functional and non-functional requirements that are
   testable.
2. **CLO2** — Design an object-oriented domain that enforces its rules, justified with SOLID and
   named patterns.
3. **CLO3** — Communicate a design with UML, from use cases to deployment, consistent with the
   code.
4. **CLO4** — Design and implement an automated test suite that covers failure paths and reports
   what it does not cover.
5. **CLO5** — Build and document an HTTP API with correct status codes, validation,
   authentication and per-object authorisation.
6. **CLO6** — Compare architectural styles and choose one with named trade-offs, recorded in an
   ADR.
7. **CLO7** — Analyse a distributed design: consistency, availability, idempotency, and a
   capacity estimate with stated assumptions.
8. **CLO8** — Deliver a working, tested, documented system and demonstrate it, including its
   limitations.

## Assessment

| Instrument | Weight | Due |
|---|---|---|
| Quizzes (13, online, auto-marked) | 10 % | weekly |
| Module labs (13) | 20 % | weekly |
| Assignments (2 per module) | 20 % | weeks 3, 6, 9, 12, 14 |
| Integrated labs (5) | 10 % | weeks 7, 10, 12, 13 |
| Final examination (2 h) | 20 % | exam period |
| Capstone (team of 1–3) | 20 % | week 14 |

Pass requirements: ≥ 40 % overall, ≥ 40 % on the capstone, and no more than two missed labs.
The full marking schemes are in `assessments/`.

## Weekly plan

| Week | Topic | Module | Assessed |
|---|---|---|---|
| 1 | Lifecycles, requirements, estimation | 01 | Quiz 01, Lab 01 |
| 2 | Objects, invariants, encapsulation | 02 | Quiz 02, Lab 02 |
| 3 | SOLID and its costs | 03 | Assignment 1, Quiz 03 |
| 4 | Patterns: strategy, adapter, observer, repository | 04 | Quiz 04, Lab 04 |
| 5 | UML: use case to deployment | 05 | Quiz 05, Lab 05 |
| 6 | Testing: levels, doubles, coverage's limits | 06 | Assignment 2, Quiz 06 |
| 7 | HTTP, REST, status codes, problem+json | 07 | Integrated lab 1 |
| 8 | FastAPI: validation, auth, dependencies | 08 | Quiz 08, Lab 08 |
| 9 | Architecture: layers, hexagonal, boundaries | 09 | Assignment 3, Quiz 09 |
| 10 | Microservices: sagas, idempotency, contracts | 10 | Integrated lab 2 |
| 11 | Distributed: CAP, replication, queues, failures | 11 | Quiz 11, Lab 11 |
| 12 | System design: capacity, caching, sharding | 12 | Assignment 4, Integrated lab 3 |
| 13 | Security and performance review | 12–13 | Quiz 12, Lab 12 |
| 14 | Capstone demonstrations | 13 | Capstone, Assignment 5 |

## Policies

- **Late work:** 10 % per day, to a maximum of three days; no submissions after solutions are
  released.
- **Academic integrity:** discussion is encouraged; submitted code must be the team's, and every
  source must be attributable. Using an AI assistant is permitted if declared: state which
  parts it produced and confirm you can explain them.
- **Accessibility:** notebooks are text-first; every diagram has a textual description in the
  surrounding prose, and labs can be completed without a graphical environment.
- **Data:** do not use real student, patient or customer data in any exercise. Use the fixtures
  printed in the labs or invent data.
