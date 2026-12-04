# Quiz 09 — Software Architecture

**Module 09 · 10 MCQs + 5 scenario questions · 20 minutes · Open book**

## Part A — Multiple choice

**1.** Architecture is best defined as:
(a) the folder structure (b) the decisions that are expensive to reverse (c) the UML diagrams
(d) the choice of framework

**2.** Which is a quality **attribute** rather than a functional requirement?
(a) the system lists courses (b) the system supports 2 000 concurrent students at p95 ≤ 400 ms
(c) the system sends email (d) the system stores grades

**3.** In a layered architecture, the dependency direction should be:
(a) persistence → business → presentation (b) presentation → business → persistence
(c) any direction (d) presentation ↔ persistence

**4.** Hexagonal architecture's main benefit is:
(a) fewer files (b) the domain is independent of frameworks and I/O, so it is fast to test and
cheap to change (c) automatic scalability (d) no need for interfaces

**5.** MVC, MVP and MVVM are all attempts to:
(a) separate UI from logic (b) remove the database (c) replace REST (d) enforce SOLID in Python

**6.** A **tier** differs from a **layer** in that a tier is:
(a) logical (b) a physical/deployment separation (c) always three (d) a UI concept

**7.** Event-driven architecture's main cost is:
(a) slower reads always (b) eventual consistency and harder debugging (c) no scalability (d) no
loose coupling

**8.** Bounded contexts help because they:
(a) reduce the number of services (b) define where a model's terms have one meaning (c) remove the
need for APIs (d) replace ADRs

**9.** An ADR should contain:
(a) only the decision (b) context, decision, consequences, alternatives (c) a diagram only
(d) a project plan

**10.** The most under-rated architecture for a small team is:
(a) microservices (b) a modular monolith (c) service-oriented architecture (d) a microkernel

## Part B — Scenario questions

**B1.** Compare layered and hexagonal architecture for a 3-person team building a student API.
State one concrete cost of each and which you would choose for a 6-week delivery.

**B2.** Your team's services must be deployed together and share one database. Name the
anti-pattern and describe the first change you would make.

**B3.** Write an ADR (context, decision, consequences, alternatives) for enforcing enrolment
capacity in the database rather than in application code.

**B4.** A stakeholder asks for "high availability and strong consistency everywhere". Explain why
that is not a free choice during a partition, and how you would split requirements per operation.

**B5.** How would you enforce the dependency rule mechanically in CI? Give the check and one reason
a human review is still needed.
