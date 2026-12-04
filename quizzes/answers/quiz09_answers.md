# Quiz 09 — Answer Key (instructor only)

## Part A

| Q | Answer | Why |
|---|---|---|
| 1 | **b** | Architecture = costly-to-reverse decisions; diagrams are views. |
| 2 | **b** | A measurable quality. |
| 3 | **b** | Presentation depends on business, business on persistence (or abstractions). |
| 4 | **b** | Domain isolation: fast tests, swappable adapters. |
| 5 | **a** | UI/logic separation with different binding styles. |
| 6 | **b** | Tier is physical. |
| 7 | **b** | Eventual consistency and debuggability. |
| 8 | **b** | One meaning per term inside the boundary. |
| 9 | **b** | Context, decision, consequences, alternatives (plus status). |
| 10 | **b** | Modular monolith: most benefit, least operational cost. |

## Part B — Model answers

**B1.** Layered: cheapest to start, familiar, one obvious place for each concern; cost — business
code tends to import the ORM directly (harder to test, harder to swap). Hexagonal: domain is
framework-free and tests are microseconds; cost — more interfaces, mapping code, and a composition
root. For a 6-week delivery by 3 people, choose **layered with a domain package that has no
framework imports** — a pragmatic middle: get the testability of hexagonal where it matters
without the full adapter ceremony.

**B2.** Distributed monolith. First change: identify the data each service actually needs, and
either (a) merge the services that cannot be separated (admit the modular monolith), or (b) give
one service ownership of each table and expose the rest through an API/event. Do not start by
adding a message broker; the coupling is in the data.

**B3.** Example: *Context* — NFR requires no oversell under concurrency; application checks read
before writing, so two requests can both observe a free seat. *Decision* — enforce with a unique
constraint plus a capacity check inside the same transaction; translate the constraint error into
a domain `Conflict`. *Consequences* — correct under concurrency; writes now need a transaction;
the repository must map `IntegrityError`; a test must assert the 409. *Alternatives* —
application lock (fails across processes), per-section queue (correct but new infrastructure),
optimistic retry (wasted work under contention).

**B4.** During a partition, a replica that cannot reach its peers must either refuse writes
(unavailable) or accept them and risk divergence (inconsistent). Choose per operation: seat
reservation and grade writes → consistency (refuse); catalogue browsing and notifications →
availability (accept, converge). Document the user-visible consequence (e.g. "enrolment may
return 503 during a partition; catalogue stays available").

**B5.** A test that imports the banned package inside `domain/` and fails, or a linter with an
import-boundary rule (e.g. `import-linter`, or a script that walks the AST for imports). Human
review is still needed because the check catches *direct* imports, not indirection through a
helper module, and because it cannot judge whether a new dependency is conceptually in the right
direction.
