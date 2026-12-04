# Software Engineering and System Design

A complete course: thirteen modules that take a student from "what is a requirement?" to
"here is the capacity plan for 40 000 concurrent users", with runnable code at every step.

!!! note "What this course is"
    A textbook-quality introduction to building software that survives contact with users:
    requirements, object-oriented design, SOLID, patterns, UML, testing, HTTP APIs, FastAPI,
    architecture, microservices, distributed systems and system design — plus a capstone.

## Start here

| If you want to… | Go to |
|---|---|
| see the whole path and the time it takes | [Learning roadmap](learning-roadmap.md) |
| look up a term quickly | [Glossary](glossary.md) · [Terminology](software-engineering-terminology.md) |
| revise one subject before an exam | the reference pages below |
| fix a broken environment or notebook | [Troubleshooting guide](troubleshooting-guide.md) |
| see the course structure and assessment | [Modules](course/modules.md) · [Syllabus](course/syllabus.md) |

## The modules

| # | Module | Reference page |
|---|---|---|
| 01 | Foundations of software engineering | [Quick reference](software-engineering-quick-reference.md) |
| 02 | Object-oriented design | [OOP reference](oop-quick-reference.md) |
| 03 | SOLID principles | [SOLID reference](solid-principles-reference.md) |
| 04 | Design patterns | [Patterns reference](design-patterns-reference.md) |
| 05 | UML and modelling | [UML reference](uml-diagram-reference.md) |
| 06 | Software testing | [Testing reference](software-testing-reference.md) |
| 07 | REST API design | [REST reference](rest-api-reference.md) |
| 08 | FastAPI | [FastAPI reference](fastapi-reference.md) |
| 09 | Software architecture | [Architecture reference](software-architecture-reference.md) |
| 10 | Microservices | [Microservices reference](microservices-reference.md) |
| 11 | Distributed systems | [Distributed systems reference](distributed-systems-reference.md) |
| 12 | System design | [System design reference](system-design-interview-reference.md) |
| 13 | Capstone project | [Capstone brief](course/modules.md) |

## How to use the repository

```text
notebooks/     13 teaching notebooks (run them; do not only read them)
labs/          13 module labs + 5 integrated labs
assignments/   two assignments per module
quizzes/       13 quizzes; answer keys in quizzes/answers/
assessments/   final exam, rubric, matrix, marking guide
examples/      runnable reference code for every domain in the course
projects/      capstone kit and alternative briefs
diagrams/      PlantUML and Mermaid sources
docs/          the reference pages you are reading now
```

Every notebook runs from a fresh kernel with no network access and no paid service. The
standard library is used wherever it can teach the concept; frameworks appear only where the
framework *is* the subject (Modules 07–08).

## The one idea

> Software engineering is the discipline of making **decisions you can defend**: with a
> requirement, a measurement, a diagram, or a test. Everything in this course is an instance
> of that sentence.
