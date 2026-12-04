# ADR-001: Layered architecture with a framework-free domain

## Status

Accepted (2026-11-02) as the target structure for a capstone submission.

**Scope note (2026-12-04, Phase 7 audit).** The runnable reference subset in
`projects/capstone/app.py` is deliberately a single module: it is the smallest thing that can
demonstrate the rules, the constraints and the HTTP contract in one file a student can read in
an afternoon. It therefore does *not* have the `domain/`, `repositories/`, `services/` and
`api/` packages described below, and the claim that "the domain has no FastAPI or SQL imports"
describes the design this ADR asks you to build, not the reference file. Your submission is
assessed against the layering in this ADR; the reference is a worked example of the rules.

## Context

The capstone has four kinds of change: business rules (capacity, enrolment limits, GPA),
delivery (HTTP routes and error shapes), persistence (schema and queries), and integration
(a notification channel). The team is small, the deadline is short, and the assessment
rewards testability and a clear dependency direction.

A single-module FastAPI application would be fastest to write, but the rules would only be
testable through HTTP, and the rubric explicitly checks that domain rules are tested without
I/O.

## Decision

Structure the code in layers:

- `domain/`: entities, rules and domain errors. Imports nothing from FastAPI or SQL.
- `repositories/`: all SQL, translating infrastructure errors into domain errors.
- `services/`: use cases orchestrating domain objects and ports.
- `api/`: routers, request/response models, one exception handler per domain error.
- `main.py`: composition root; the only place that constructs concrete adapters.

Dependencies point inwards, and the domain is tested directly.

## Consequences

**Positive**

- Domain tests run in milliseconds with no database or HTTP, so the rule suite is fast
  enough to run on every save.
- Swapping SQLite for PostgreSQL touches the repository only.
- HTTP concerns (status codes, problem+json) exist in one place.

**Negative**

- More files and more mapping code than a single module; a 200-line feature becomes five
  small files.
- Duplicate-shaped models (domain entity, request model, response model) require mapping
  functions that must be kept in step.
- A newcomer must learn the layering before changing a rule.

## Alternatives considered

1. **Single-module FastAPI app.** Fastest to write; rejected because the rules would only be
   testable via HTTP, which the rubric penalises and which slows every future change.
2. **Full hexagonal architecture with ports for every collaborator.** Better isolation than
   needed here: with one database and one delivery mechanism, port-per-collaborator adds
   indirection without a second implementation. Chosen as a middle ground: ports for the
   repository (because tests use an in-memory implementation), direct calls elsewhere.
