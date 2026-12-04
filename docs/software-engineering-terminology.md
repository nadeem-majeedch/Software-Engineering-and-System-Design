# Software Engineering Terminology

Terms grouped by area, with the distinction that students most often get wrong. For a
single alphabetical list with definitions, see [`glossary.md`](glossary.md).

## Process and lifecycle

| Term | Precise meaning | Common confusion |
|---|---|---|
| Lifecycle model | The organising pattern of phases and feedback | not the same as "methodology" |
| Agile | A set of values and principles (2001 manifesto) | not a specific process; Scrum is a process |
| Scrum | A framework: roles, artefacts, events, timeboxes | not a synonym for agile |
| Sprint | A fixed timebox producing a usable increment | not a deadline for a feature list |
| Velocity | Points completed per sprint | not a performance measure for individuals |
| Increment | The working product at the end of a sprint | not "the code we wrote" |
| Spike | A timeboxed investigation to reduce uncertainty | not a bug fix |
| Definition of done | The team's checklist for "complete" | not the same as acceptance criteria |
| Technical debt | Future cost created by a shortcut | not only "bad code"; deliberate debt is legitimate |
| Refactoring | Behaviour-preserving restructure | not rewriting, not fixing bugs |

## Requirements

| Term | Precise meaning | Common confusion |
|---|---|---|
| Functional requirement | A behaviour the system must perform | not a constraint |
| Non-functional requirement | A quality with a measure | "must be fast" is not an NFR |
| Constraint | A boundary on the solution (platform, regulation) | not a behaviour |
| Quality-attribute scenario | Source→stimulus→artefact→environment→response→measure | the only testable NFR form |
| Acceptance criterion | A checkable condition for a story | not a test case |
| MoSCoW | Must/Should/Could/Won't prioritisation | not a schedule |
| Traceability | Link from requirement to design, code, test | not documentation for its own sake |

## Design

| Term | Precise meaning | Common confusion |
|---|---|---|
| Abstraction | Exposing what, hiding how | not "vague" |
| Encapsulation | Bundling state with the operations that keep it valid | not merely private fields |
| Coupling | Degree of dependence between modules | lower is usually better |
| Cohesion | Degree to which a module's parts belong together | higher is usually better |
| Polymorphism | One interface, many implementations | not only inheritance |
| Composition | Has-a relationship with ownership of lifetime | different from aggregation |
| Aggregation | Has-a without ownership of lifetime | often over-used; plain association usually suffices |
| Design pattern | Named solution to a recurring design problem | not a library or a code snippet |
| Anti-pattern | A common solution that looks right and is not | not simply "bad code" |
| Dependency injection | Supplying dependencies from outside | not the same as a framework |
| Inversion of control | The framework calls you | broader than DI |

## Architecture

| Term | Precise meaning | Common confusion |
|---|---|---|
| Architecture | Decisions expensive to reverse | not "the diagram" |
| Component | A deployable or replaceable unit with a contract | not a class |
| Module | A unit of code organisation | not necessarily deployable |
| Layer | A logical grouping by responsibility | not a tier |
| Tier | A physical/deployment separation | not a layer |
| Port / adapter | Interface owned inside; implementation outside | adapter is not a decorator |
| Bounded context | A boundary within which a model has one meaning | not a microservice (though often aligned) |
| ADR | Architecture decision record | not a design document |
| Monolith | One deployable unit | modular monolith ≠ big ball of mud |
| Distributed monolith | Services that must deploy together | the worst of both worlds |

## Testing

| Term | Precise meaning | Common confusion |
|---|---|---|
| Error / fault / failure | Human mistake → defect → wrong behaviour | often used interchangeably |
| Verification / validation | Built right / built the right thing | both are needed |
| Unit test | Tests one unit in isolation | "isolated" means no I/O, not "one assert" |
| Integration test | Tests modules together with real dependencies | not "any test with a database" |
| Mock / stub / fake | Interaction recorder / canned response / working lightweight impl. | over-mocking is a real hazard |
| Test oracle | The rule deciding pass/fail | a test without one asserts nothing |
| Coverage | Proportion of code executed | high coverage ≠ good tests |
| Mutation testing | Injecting faults to check the tests detect them | a measure of test *quality* |
| Flaky test | Non-deterministic result | always a defect |
| Regression test | A test that guards existing behaviour | not only "old tests" |

## Web and APIs

| Term | Precise meaning | Common confusion |
|---|---|---|
| Authentication | Who you are | not authorisation |
| Authorisation | What you may do | often conflated with the above |
| Idempotent | Repeating has the same effect as once | the response may differ |
| Safe | Read-only, no state change | not the same as idempotent |
| Stateless | Server keeps no client session state between requests | does not mean "no database" |
| Resource | A thing identified by a URI | not an action |
| 401 / 403 | Not authenticated / not permitted | the most common status-code error |
| 422 | Well-formed but semantically invalid | not the same as 400 (malformed) |
| JWT | Signed claims container | signed ≠ encrypted |
| CORS | Browser policy for cross-origin requests | not a server-side security control |
| Rate limiting | Bounding request rate | not the same as throttling in code |

## Distributed systems

| Term | Precise meaning | Common confusion |
|---|---|---|
| Latency / throughput | Time per request / requests per time | independent quantities |
| Partial failure | Some components fail while others work | the defining difficulty |
| Replication | Copies of data on multiple nodes | not the same as backup |
| Partition | Network split between nodes | not a database partition (shard) |
| Consistency | Agreement between replicas | several distinct models |
| CAP | During a partition, choose C or A | not "pick 2 of 3" |
| Eventual consistency | Replicas converge when writes stop | not "no consistency" |
| Linearizability | Operations appear atomic in real-time order | the strongest common model |
| Quorum | Writes to W, reads from R, `R + W > N` | guarantees overlap, not linearizability |
| Consensus | Agreement on one order of operations | not the same as replication |
| Fencing token | Monotonic token rejecting stale writers | the part a lock alone misses |
| Saga | Local transactions with compensations | not a distributed transaction |
| At-least-once | No loss, possible duplicates | requires idempotent consumers |
| Exactly-once | End-to-end, across a network: not achievable | only within one system |

## Performance and scale

| Term | Precise meaning | Common confusion |
|---|---|---|
| Scalability | Maintains performance as load grows | not the same as performance |
| Availability | Fraction of time usable | not reliability |
| Reliability | Correct behaviour over time | not availability |
| p95 / p99 | 95th/99th percentile latency | averages hide tails |
| Vertical scaling | Bigger machine | not "more machines" |
| Horizontal scaling | More machines | requires statelessness |
| Sharding | Splitting data across nodes | not "partitioning a table" |
| Cache hit ratio | Fraction served from cache | the only number that justifies a cache |
| Back-pressure | Slowing producers to match consumers | not "increasing the queue" |
| RTO / RPO | Time to recover / data you may lose | both needed for a DR plan |
