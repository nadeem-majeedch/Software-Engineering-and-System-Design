# Recommended Learning Roadmap

The course is linear by design, but learners arrive with different backgrounds. Three
routes below: standard, fast-track, and post-course.

## 0. Before you start (2–6 hours)

| Task | Why |
|---|---|
| Install Python 3.10+ and create the virtual environment | every module assumes it |
| Run one notebook end to end (`SE01`) | proves the toolchain works |
| Read `docs/troubleshooting-guide.md` | saves an hour later |
| Skim `syllabus/course-outline.md` | know where you are going |

If you cannot run a notebook, stop and fix that first. Everything else depends on it.

## 1. Standard route (one module per week, 14 weeks)

| Week | Module | Minimum you must be able to do afterwards |
|---|---|---|
| 1 | 01 Foundations | Write a testable NFR and a problem statement |
| 2 | 02 OOP | Design a class model with composition, not inheritance, where appropriate |
| 3 | 03 SOLID | Refactor a 100-line function into cooper ating classes and explain each move |
| 4 | 04 Patterns | Choose a pattern for a problem and name its cost |
| 5 | 05 UML | Produce five diagram types for one system |
| 6 | 06 Testing | Write a suite with boundary values and one mocked dependency |
| 7 | 07 REST | Design endpoints with correct status codes and idempotency |
| 8 | 08 FastAPI | Ship an API with auth, validation, persistence and tests |
| 9 | 09 Architecture | Compare two architectures for the same scenario with an ADR |
| 10 | 10 Microservices | Explain why you would *not* use them for your project |
| 11 | 11 Distributed | Explain CAP correctly and prove `R + W > N` |
| 12 | 12 System design | Produce a design document with estimates and bottlenecks |
| 13–14 | 13 Capstone | Integrate everything in a system you can demo |

## 2. Fast-track route (for experienced developers, 5 weeks)

| Week | Focus | Skip |
|---|---|---|
| 1 | 01 §4.12–4.17 (requirements, debt), 03, 04 selection guide | SDLC history, most MCQ practice |
| 2 | 05 (diagrams you will actually use), 06 (pyramid, BVA, doubles) | exhaustive test taxonomy |
| 3 | 07, 08 | basic HTTP material |
| 4 | 09, 10, 11 | pattern catalogues you already know |
| 5 | 12, 13 | — |

Fast-track learners should still do the capstone: it is where the integration is tested.

## 3. Post-course progression

| Direction | Next steps |
|---|---|
| Backend engineering | PostgreSQL performance, message brokers, observability tooling, Kubernetes basics |
| Architecture | Domain-Driven Design (Evans), *Software Architecture: The Hard Parts*, ADR practice on a real system |
| Reliability | Google SRE book, chaos engineering, incident response drills |
| Data engineering | Kafka/stream processing, warehouse modelling, data contracts |
| Security | OWASP ASVS, threat modelling, secure SDLC |
| Teaching | Adapt these notebooks; the percent-format workflow makes editing practical |

## 4. Reading order that matches the course

| Stage | Book | Chapters |
|---|---|---|
| Foundations | Sommerville, *Software Engineering* | 1–4, 9 |
| Design | Martin, *Clean Code* + *Clean Architecture* | Clean Code 1–10; Clean Architecture 1–9 |
| Patterns | Gamma et al., *Design Patterns* | as a reference, not cover to cover |
| Modelling | Fowler, *UML Distilled* | all (it is short) |
| Testing | Meszaros, *xUnit Test Patterns* | 1–9 |
| APIs | Richardson, *RESTful Web APIs* | 1–6 |
| Architecture | Richards & Ford, *Fundamentals of Software Architecture* | all |
| Distributed | Kleppmann, *Designing Data-Intensive Applications* | 1–9, 11 |
| Resilience | Nygard, *Release It!* | 4–8 |

Check editions and chapter numbers against your copy; do not trust a citation you have not
opened.

## 5. Practice habits that separate good from adequate

1. **Run the code.** Reading a notebook without executing it teaches recognition, not skill.
2. **Predict before you run.** Write your expected output, then compare — the mismatch is
   where learning happens.
3. **Break things deliberately.** Remove a constraint, delete a test, and observe the
   failure. Understanding a failure mode beats memorising its name.
4. **Explain it to someone.** If you cannot explain why a cache needs a TTL in two
   sentences, you do not yet know it.
5. **Keep a decision log.** Every project: one paragraph per decision, with the alternative
   you rejected. This is the habit employers notice.
6. **Do the capstone twice** if you have time: once to finish, once to improve the design
   with what you learned.

## 6. Self-assessment checkpoints

| After module | You should be able to, unaided |
|---|---|
| 03 | Refactor a class with three responsibilities and justify the split |
| 06 | Write a test that fails for the right reason, and fix the code |
| 08 | Add a role-checked endpoint with tests, without copying the notebook |
| 10 | Argue both sides of "should this be microservices?" in 200 words |
| 12 | Estimate QPS and storage for a described product in 10 minutes |
| 13 | Demo a system, then answer "what breaks at 10× load?" with numbers |
