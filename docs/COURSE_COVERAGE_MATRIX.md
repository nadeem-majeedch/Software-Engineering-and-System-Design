# Course Coverage Matrix

Three views of the same curriculum: **topic → module → artefact → CLO**, **CLO → instrument**, and
**requested item → where it is**. Use the third when checking a specification against the
repository.

## 1. Topic coverage

| Topic | Module | Notebook §§ | Lab | Quiz | Assignments | Reference page |
|---|---|---|---|---|---|---|
| Software engineering, quality, lifecycles | 01 | 4, 5, 7 | 01 | 01 | 1.1, 1.2 | `docs/software-engineering-quick-reference.md` |
| Requirements (functional, non-functional, scenarios) | 01 | 4.13, 7.1 | 01 | 01 | 1.2 | same |
| Estimation, technical debt, ethics | 01 | 4.17, 4.18, 7.3, 7.4 | 01 | 01 | 1.2 | same |
| Objects, encapsulation, invariants | 02 | 4, 7 | 02 | 02 | 2.1, 2.2 | `docs/oop-quick-reference.md` |
| Inheritance vs composition, polymorphism | 02 | 4, 7 | 02 | 02 | 2.1 | same |
| SOLID (five principles and their costs) | 03 | 4, 7 | 03 | 03 | 3.1, 3.2 | `docs/solid-principles-reference.md` |
| Strategy, adapter, observer, repository, factory | 04 | 4, 8 | 04 | 04 | 4.1, 4.2 | `docs/design-patterns-reference.md` |
| Use case, class, sequence, component, deployment | 05 | 6 | 05 | 05 | 5.1, 5.2 | `docs/uml-diagram-reference.md` |
| Test levels, doubles, coverage's limits, TDD | 06 | 4, 7 | 06 | 06 | 6.1, 6.2 | `docs/software-testing-reference.md` |
| HTTP, resources, status codes, problem+json | 07 | 4, 8 | 07 | 07 | 7.1, 7.2 | `docs/rest-api-reference.md` |
| Pagination, versioning, caching, ETag | 07 | 4, 8 | 07 | 07 | 7.2 | same |
| FastAPI, validation, dependencies, auth | 08 | 4, 7 | 08 | 08 | 8.1, 8.2 | `docs/fastapi-reference.md` |
| Layering, hexagonal, boundaries, ADRs | 09 | 4, 6, 7 | 09 | 09 | 9.1, 9.2 | `docs/software-architecture-reference.md` |
| Quality-attribute scenarios | 09 | 4 | 09 | 09 | 9.2 | same |
| Services, sagas, idempotency, contracts | 10 | 4, 8 | 10 | 10 | 10.1, 10.2 | `docs/microservices-reference.md` |
| CAP, replication, quorums, queues, failure modes | 11 | 4, 7 | 11 | 11 | 11.1, 11.2 | `docs/distributed-systems-reference.md` |
| Capacity, Little's Law, caching, sharding, rate limiting | 12 | 4, 7, 8 | 12 | 12 | 12.1, 12.2 | `docs/system-design-interview-reference.md` |
| End-to-end design and delivery | 13 | 4–9 | 13 | 13 | 13.1, 13.2 | `docs/software-architecture-reference.md` |

## 2. CLO coverage

| CLO | Taught in | Practised in | Assessed in |
|---|---|---|---|
| CLO1 Requirements | 01 | labs 01, integrated 2 | quiz 01, assignment 1.2, exam A1/B1 |
| CLO2 Domain design | 02, 03, 04 | labs 02–04, integrated 1 | quizzes 02–04, assignments 2.x–4.x, exam A3, capstone |
| CLO3 Modelling | 05, 09 | labs 05, 09, integrated 2 | quizzes 05, 09, assignments 5.x, 9.x, exam C1 |
| CLO4 Testing | 06 | lab 06, integrated 3 | quiz 06, assignment 6.x, exam A6, capstone tests |
| CLO5 APIs | 07, 08 | labs 07, 08, integrated 3 | quizzes 07, 08, assignments 7.x–8.x, exam A5/B3/B4 |
| CLO6 Architecture | 09, 10 | labs 09, 10, integrated 2, 4 | quizzes 09, 10, assignments 9.x, 10.x, exam A7/A8/C1 |
| CLO7 Distributed and scale | 11, 12 | labs 11, 12, integrated 4, 5 | quizzes 11, 12, assignments 11.x, 12.x, exam A9/A10/B2/C2 |
| CLO8 Delivery | 13 | labs 13, all integrated labs | assignments 13.x, capstone rubric |

## 3. Requested item → location

| Requested | Present | Location |
|---|---|---|
| 13 modules with fixed notebook names | yes | `notebooks/SE01_*.ipynb` … `SE13_*.ipynb` |
| 18 sections per notebook, fixed order | yes | every notebook; checked by validator and pytest |
| ≥ 13 labs, one per module | yes (13) | `labs/lab01…lab13` |
| ≥ 5 integrated labs | yes (5) | `labs/integrated/` |
| ≥ 2 assignments per module | yes (26) | `assignments/module01…13.md` |
| ≥ 10 MCQs per module | yes | §13 of each notebook, and each quiz |
| ≥ 5 scenario questions per module | yes | §15 of each notebook, and each quiz |
| Separate instructor answer keys | yes | `quizzes/answers/` |
| Final exam | yes | `assessments/final_exam.md` (+ marking guide in `assessments/rubrics/`) |
| Rubrics | yes | `assessments/capstone_rubric.md`, marking guide |
| Assessment matrix | yes | `assessments/assessment_matrix.md` |
| 16 named docs + glossary/terminology/roadmap/troubleshooting | yes | `docs/` (see §1 above and README) |
| Mermaid diagrams | yes | inside every notebook, plus `diagrams/mermaid/` |
| PlantUML sources | yes (4) | `diagrams/plantuml/` |
| Runnable examples in 8 topic folders | yes (8) | `examples/` |
| `projects/` | yes | capstone kit + 4 alternative briefs |
| `tests/` | yes (3 modules) | `tests/` |
| `site/` and MkDocs config | yes | `site/assets/`, `mkdocs.yml` |
| CI workflows for validation and Pages | yes (2) | `.github/workflows/` |
| Syllabus, 5 files | yes | `syllabus/` |
| README, LICENSE, CONTRIBUTING, CODE_OF_CONDUCT | yes | repository root |
| Four final reports | yes | `docs/` (this file and three others) |

## 4. Gaps and partial coverage

Honest list; each is also in [KNOWN_LIMITATIONS.md](KNOWN_LIMITATIONS.md).

| Item | Status |
|---|---|
| Notebooks' printed outputs reproduced by CI | Partial: notebooks execute in CI; the *text* expected outputs are not diffed automatically |
| PlantUML rendering | Not verified (no runtime installed) |
| Accessibility audit of the site | Not performed |
| Video/audio material | Not requested, not present |
| Localisation | English only |
| Automated grading of labs and assignments | Not built; they are instructor-marked |
