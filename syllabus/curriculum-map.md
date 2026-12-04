# Curriculum Map

Every syllabus topic, the module that teaches it, and the artefact that assesses it. Use
this table to check coverage: a topic with no assessment is a topic students will skip.

## Part I — Foundations

| Topic | Module § | Artefact |
|---|---|---|
| What software engineering is; software vs program | 01 §4.1 | quiz01 Q1–Q2 |
| Characteristics of quality software | 01 §4.2 | quiz01 Q3 |
| SDLC models (Waterfall, V, iterative, spiral) | 01 §§4.3–4.6 | lab01 task 2 |
| Agile, Scrum, Kanban, DevOps | 01 §§4.7–4.10 | lab01 task 4 |
| Project management, estimation | 01 §4.11 | assignment 1.1 |
| Requirements: functional, non-functional, feasibility | 01 §§4.12–4.14 | assignment 1.2, capstone |
| Documentation, maintenance, technical debt | 01 §§4.15–4.17 | quiz01 Q7–Q9 |
| Ethics | 01 §4.18 | quiz01 Q10, scenario Q3 |

## Part II — Design

| Topic | Module § | Artefact |
|---|---|---|
| Paradigms; procedural vs OOP | 02 §§4.1–4.2 | quiz02 Q1 |
| Classes, objects, constructors, encapsulation | 02 §§4.3–4.6 | lab02 tasks 1–2 |
| Inheritance, polymorphism, overriding | 02 §§4.7–4.9 | lab02 task 3 |
| Composition, aggregation, association | 02 §4.10 | assignment 1.1 |
| Abstract classes vs interfaces | 02 §§4.11–4.12 | quiz02 Q5 |
| Coupling and cohesion | 02 §4.13 | lab02 task 5 |
| OOA/D; maintainable Python | 02 §§4.14–4.16 | library/student/banking examples |
| SRP, OCP, LSP, ISP, DIP | 03 §§4.1–4.5 | lab03 (five refactorings) |
| DRY, KISS, YAGNI, naming, readability | 03 §§4.6–4.9 | assignment 1.2 |
| Refactoring, code smells | 03 §4.10 | lab03 task 6 |
| Dependency injection / inversion | 03 §4.11 | lab03 task 5, capstone |
| Creational patterns (5) | 04 §§4.1–4.5 | lab04 task 1, quiz04 |
| Structural patterns (6) | 04 §§4.6–4.11 | lab04 task 2 |
| Behavioural patterns (8) | 04 §§4.12–4.19 | lab04 task 3 |
| Confusable pairs; selection guide | 04 §§4.20–4.21 | quiz04 Q8–Q10 |
| UML structural diagrams | 05 §§4.1–4.6 | lab05 tasks 1–3 |
| UML behavioural diagrams | 05 §§4.7–4.11 | lab05 tasks 4–6 |
| Relationships and multiplicity | 05 §4.12 | quiz05 Q4–Q7 |

## Part III — Quality

| Topic | Module § | Artefact |
|---|---|---|
| Verification vs validation; testing principles | 06 §§4.1–4.3 | quiz06 Q1–Q3 |
| Test levels (unit → acceptance) | 06 §4.4 | lab06 task 1 |
| Static/dynamic, manual/automated | 06 §4.5 | quiz06 Q5 |
| Black-box techniques: BVA, equivalence, decision tables | 06 §4.6 | lab06 task 3 |
| White-box and coverage | 06 §4.7 | lab06 task 5 |
| TDD and BDD | 06 §4.8 | lab06 task 6 |
| Mocking, test doubles | 06 §4.9 | lab06 task 4 |
| CI | 06 §4.10 | `.github/workflows/validate-course.yml` |

## Part IV — Implementation

| Topic | Module § | Artefact |
|---|---|---|
| HTTP semantics, methods, status codes | 07 §§4.2–4.5 | lab07 task 2 |
| REST constraints, resources, naming | 07 §§4.6–4.8 | lab07 task 3 |
| Idempotency, versioning, pagination | 07 §§4.9–4.12 | assignment 2.1 |
| Errors, validation, security, rate limits | 07 §§4.13–4.17 | lab07 task 5 |
| OpenAPI, API testing | 07 §§4.18–4.20 | lab07 task 6 |
| FastAPI routing, pydantic, dependencies | 08 §§4.2–4.6 | lab08 tasks 1–3 |
| AuthN/AuthZ, JWT, hashing | 08 §§4.7–4.9 | lab08 task 4 |
| SQLAlchemy/SQLite/PostgreSQL, migrations | 08 §§4.10–4.12 | lab08 task 5 |
| Logging, configuration, security hardening | 08 §§4.14–4.16 | capstone |

## Part V — Structure at scale

| Topic | Module § | Artefact |
|---|---|---|
| Architecture vs design; quality attributes | 09 §§4.1–4.4 | lab09 task 1 |
| Layered, three-tier, MVC/MVP/MVVM | 09 §§4.5–4.8 | lab09 task 2 |
| Clean and hexagonal (ports and adapters) | 09 §§4.9–4.11 | lab09 task 3 |
| Event-driven, SOA, monolith, microkernel | 09 §§4.12–4.15 | quiz09 |
| DDD, bounded contexts, ADRs | 09 §§4.16–4.18 | assignment 2.3 |
| Monolith vs microservices; decomposition | 10 §§4.1–4.4 | lab10 task 1 |
| Gateway, discovery, sync/async communication | 10 §§4.5–4.9 | lab10 task 3 |
| Data per service, saga, eventual consistency | 10 §§4.10–4.12 | lab10 task 4 |
| Resilience: circuit breaker, retry, timeout, idempotency | 10 §4.13 | lab10 task 5 |
| Observability, security | 10 §§4.14–4.15 | quiz10 |

## Part VI — Operation

| Topic | Module § | Artefact |
|---|---|---|
| Distributed characteristics, latency/throughput | 11 §§4.1–4.4 | lab11 task 1 |
| Partial failure, replication, quorums | 11 §§4.5–4.7 | lab11 task 2 |
| CAP, consistency models | 11 §§4.8–4.11 | quiz11 Q4–Q7 |
| Coordination, leader election, consensus | 11 §§4.12–4.13 | quiz11 Q8 |
| Queues, pub/sub, idempotency, distributed transactions | 11 §§4.14–4.17 | lab11 task 4 |
| Observability, SRE, resilience patterns | 11 §§4.18–4.20 | assignment 2.2 |
| Requirements and capacity estimation | 12 §§4.1–4.2 | lab12 task 1 |
| Scaling, load balancing, caching, CDN | 12 §§4.4–4.6 | lab12 task 2 |
| Indexing, replication, partitioning, sharding | 12 §4.7 | lab12 task 3 |
| Queues, rate limiting, back-pressure | 12 §§4.8–4.9 | lab12 task 4 |
| HA, DR, monitoring, tracing | 12 §4.10 | quiz12 |
| Six worked designs | 12 §8 | design document |

## Part VII — Integration

| Topic | Module § | Artefact |
|---|---|---|
| Requirements + NFRs for the capstone | 13 §§4.1–4.3 | capstone spec |
| UML package | 13 §6 | capstone diagrams |
| Domain, persistence, API, auth, tests | 13 §7 | capstone code |
| Milestones M1–M5 | 13 §9 | milestone demos |
| ADRs, scalability, deployment | 13 §9 (M5) | capstone documentation |
