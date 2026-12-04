# Software Engineering Quick Reference

A one-page-per-topic summary of Module 01. Use it for revision; the reasoning is in the
notebook.

## 1. Definitions that are often confused

| Term | Meaning |
|---|---|
| Program | Code that solves a problem for its author |
| Software product | Code plus documentation, tests, configuration, support and a lifecycle |
| Software engineering | The disciplined application of engineering to software across its whole life |
| Software crisis | The 1960s observation that projects routinely overran and failed |
| Technical debt | The future cost of a shortcut taken now; can be deliberate or accidental |

## 2. Quality attributes

| Attribute | Question | How it is measured |
|---|---|---|
| Correctness | Does it do what is specified? | defect rate, test pass rate |
| Reliability | Does it keep doing it? | MTBF, error rate over time |
| Availability | Is it up when needed? | uptime %, downtime per month |
| Performance | How fast, at what load? | p50/p95/p99 latency, throughput |
| Scalability | Does it stay fast as load grows? | latency-vs-load curve |
| Maintainability | Can it be changed safely? | change lead time, defect injection rate |
| Testability | Can behaviour be checked cheaply? | test runtime, coverage of rules |
| Usability | Can the intended user succeed? | task success rate, time on task |
| Security | Can it resist misuse? | findings per audit, time to patch |
| Portability | Can it run elsewhere? | platforms supported |

**Attributes trade off.** Encrypting every field improves security and costs latency;
caching improves latency and risks staleness. There is no "all of the above" option.

## 3. Lifecycle models

| Model | Shape | Good when | Fails when |
|---|---|---|---|
| Waterfall | sequential phases | requirements stable, regulated, small | requirements will change |
| V-model | waterfall + matching test levels | safety-critical, verification-heavy | exploration needed |
| Iterative | repeated cycles, each refining | requirements partly known | cycles too long to learn from |
| Incremental | system delivered in slices | value can ship in parts | slices are not independently useful |
| Spiral | iterations with explicit risk analysis | high-risk, large, novel | risk analysis becomes ceremony |
| Agile | short iterations, working software, feedback | changing requirements, engaged customer | no customer access, or "agile" without discipline |

**Choosing** is an exercise in matching the model to *uncertainty* and *consequence of
failure*. A payment switch and a marketing site do not need the same process.

## 4. Scrum in 90 seconds

- **Roles:** Product Owner (what), Scrum Master (process), Developers (how).
- **Artefacts:** product backlog, sprint backlog, increment.
- **Events:** sprint (1–4 weeks), planning, daily standup, review, retrospective.
- **Measures:** velocity (points per sprint), burndown, cycle time.
- **Common failure:** using Scrum vocabulary while keeping waterfall decision rights. The
  ceremonies are not the point; the feedback loop is.

**Kanban** differs by limiting work in progress and pulling work when capacity frees,
rather than committing to a fixed sprint scope. It suits support and continuous delivery.

## 5. Requirements

| Type | Example | Test |
|---|---|---|
| Functional | "A student can drop a course before the deadline" | Can a test observe it? |
| Non-functional | "Enrolment p95 ≤ 400 ms at 2 000 concurrent users" | Is there a number and a load? |
| Constraint | "Must run on the institution's PostgreSQL 15" | Is it a boundary, not a behaviour? |

**Quality-attribute scenario** (the only NFR template worth memorising):
`source → stimulus → artefact → environment → response → measure`.

**MoSCoW** for priority: Must, Should, Could, Won't. **INVEST** for user stories:
Independent, Negotiable, Valuable, Estimable, Small, Testable.

## 6. Estimation

- **Story points** measure relative size, not time; velocity converts points to schedule.
- **Cone of uncertainty:** estimates at project start are typically off by 4×; they
  narrow only as work is done.
- **Planning fallacy:** people estimate best-case. Use reference-class forecasting — how
  long did *similar* work actually take?
- **Brooks's law:** adding people to a late project makes it later, because
  communication paths grow as n(n−1)/2.

## 7. Maintenance

| Category | Share (typical) | Example |
|---|---|---|
| Corrective | ~20 % | fixing a defect |
| Adaptive | ~25 % | new OS, new regulation |
| Perfective | ~50 % | new feature, performance |
| Preventive | ~5 % | refactoring, dependency upgrades |

**Most cost is not writing code; it is reading it.** That is the economic argument for
naming, structure, tests and documentation.

## 8. Technical debt

Record debt as you take it: what was shortcut, why, what it will cost, and the trigger to
pay it back ("when daily volume exceeds 10 000, replace the polling with a queue"). Debt
with no record is not debt, it is an unknown liability.

## 9. Ethics checklist

1. Who is affected by a defect, and how badly?
2. What data am I collecting, and do I need it?
3. Can I explain the decision to the person affected?
4. Am I claiming a behaviour I have not tested?
5. Would I be comfortable if this decision were published?

## 10. Exam-ready one-liners

- A requirement without a measure is a wish.
- The cheapest defect to fix is the one caught in review; the most expensive is the one
  the user finds.
- Process exists to reduce the cost of being wrong, not to demonstrate effort.
- Documentation is a product feature for the next engineer.
