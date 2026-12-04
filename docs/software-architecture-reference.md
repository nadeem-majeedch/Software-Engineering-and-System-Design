# Software Architecture Reference

## 1. What architecture is

Architecture is the set of decisions that are **expensive to reverse**: the decomposition
into components, the communication between them, the data ownership, and the quality
attributes those choices make possible or impossible. Everything else is detailed design.

**Architecture ≠ diagram.** A diagram is a view. The architecture is the constraints the
system enforces.

## 2. Quality attributes drive structure

| Attribute | Structural consequence |
|---|---|
| Modifiability | boundaries around likely change; stable interfaces |
| Testability | dependencies injected; no I/O in rules |
| Performance | fewer hops, caching, batching, data locality |
| Scalability | stateless services, partitioned data |
| Availability | redundancy, health checks, failover, no single point |
| Security | trust boundaries, least privilege, input validation at edges |
| Deployability | independent units, migrations, backward compatibility |
| Operability | logs, metrics, traces, health endpoints |

**The trade-off rule:** every structural choice buys one attribute at another's expense.
Recording which one you bought is the architect's job.

## 3. Styles

| Style | Shape | Strengths | Costs |
|---|---|---|---|
| Layered | presentation → business → persistence | simple, familiar, testable layers | layers can become pass-through boilerplate |
| Three-tier | client / app / data | clear separation, scales each tier | network latency between tiers |
| Client-server | request/response | simple, cacheable | server is a bottleneck |
| MVC / MVP / MVVM | UI separated from model | UI testability | extra indirection; framework-specific |
| Clean / hexagonal | domain at centre, ports and adapters | domain independent of frameworks; highly testable | more code and mapping |
| Event-driven | producers → bus → consumers | decoupling, buffering, extensibility | eventual consistency, harder debugging |
| SOA | coarse services with a bus | reuse across the enterprise | heavy governance |
| Monolith (modular) | one deployable, strong internal modules | simple ops, fast refactors, one transaction | one scaling unit; module discipline required |
| Microkernel | core + plugins | extensibility, isolation of variants | plugin contract complexity |
| Microservices | many small deployables | independent scaling and deployment | distributed-systems cost (Module 10) |

**The most under-rated style is the modular monolith.** It gives most of the modularity
benefit with none of the network cost, and it is the right default until a specific
quality attribute forces distribution.

## 4. Clean / hexagonal in practice

```
        ┌───────────── adapters (HTTP, DB, queue) ─────────────┐
        │                                                      │
   [ inbound port ] → [ application services ] → [ outbound port ]
        │                     │                                │
        └─────────────── domain model (pure) ─────────────────┘
```

Rules:

1. Dependencies point **inwards**.
2. The domain imports nothing from frameworks.
3. Ports are owned by the inside; adapters implement them.
4. Wiring happens in a **composition root** (`main.py`), nowhere else.

The payoff is concrete: the domain runs in microseconds in tests, and swapping SQLite for
PostgreSQL touches one adapter.

## 5. Architecture Decision Records (ADRs)

```markdown
# ADR-004: Enforce enrolment capacity in the database

## Status
Accepted (2026-11-02)

## Context
NFR-2 requires no oversell under concurrency. Application-level checks read state
before writing and cannot prevent two requests from both observing a free seat.

## Decision
Enforce capacity with a conditional insert inside one transaction, and a UNIQUE
constraint on (student_id, section_id).

## Consequences
- Correct under concurrent writers.
- The service must translate IntegrityError into a domain Conflict.
- Capacity checks now require a transaction, so read-only paths stay cheap but write
  paths cannot be batched trivially.

## Alternatives considered
- Application lock: fails across processes.
- Queue per section: correct, but adds infrastructure for today's load.
```

ADRs are cheap, reviewable, and answer the question every newcomer asks: *why is it like
this?* Store them in `docs/adr/` (or `projects/capstone/docs/adr/`), numbered, immutable —
supersede rather than edit.

## 6. Evaluating an architecture

Ask in this order:

1. **What are the top three quality attributes, with numbers?** No numbers, no evaluation.
2. **Which component fails first at 10× load?** (Module 12 method.)
3. **What happens when each dependency is down for 30 seconds?**
4. **What is the blast radius of a bad deploy?** Canary? Rollback time?
5. **Where does data live, and who owns writes?** Two writers to one row is a design bug.
6. **What is the cost of a schema change?** Online? Downtime?
7. **Can a new developer run it locally in an hour?**
8. **Which decisions are irreversible, and are they recorded?**

## 7. Architecture smells

| Smell | Symptom | Remedy |
|---|---|---|
| Distributed monolith | services deploy together; one change touches five repos | merge them, or fix the boundaries |
| Chatty services | dozens of calls per request | coarser boundaries, batching, caching |
| Shared database | every service writes the same tables | data ownership per service |
| Cyclic dependencies | package import cycle | dependency inversion, extract |
| God service | one service holds most of the domain | split by business capability |
| Layer cake with no rules | controllers calling repositories directly | enforce the dependency rule in CI |
| Golden hammer | microservices for a 3-person team | modular monolith |

## 8. Documentation that stays true

- **Context diagram** (one page): who uses it, what it talks to.
- **Container/component views** for the parts that change.
- **ADRs** for irreversible choices.
- **Runbook**: how to deploy, roll back, and diagnose the top five alerts.
- **Quality-attribute scenarios** with the current measured values.

Anything else tends to rot. Prefer few diagrams that are generated from source and
reviewed in pull requests over a heavy document nobody updates.

## 9. Review questions for a student submission

- Can you name the bounded contexts, and does the code follow them?
- Where is the dependency rule enforced (not just described)?
- What happens on a duplicate request? On a timeout? On a partial failure?
- Which quality attribute does each pattern you used actually serve?
- What would you change at 10× traffic, and what would you refuse to change?
