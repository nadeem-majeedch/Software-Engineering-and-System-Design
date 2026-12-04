# Glossary

Alphabetical definitions. Cross-references use *italics*. For grouped, contrastive
explanations see [`software-engineering-terminology.md`](software-engineering-terminology.md).

**ACID** — Atomicity, Consistency, Isolation, Durability: the classic transaction
guarantees of a relational database.

**ADR (Architecture Decision Record)** — A short, immutable document recording a decision,
its context, its consequences and the alternatives considered.

**Aggregation** — A "has-a" association where the part can outlive the whole.

**Agile** — A set of values and principles favouring working software, collaboration and
response to change over comprehensive documentation and fixed plans.

**Anti-pattern** — A recurring solution that appears sound but produces negative
consequences.

**API gateway** — An edge component handling routing, authentication and rate limiting for
backend services.

**Association** — A structural relationship between types; the generic UML term.

**At-least-once** — Message delivery guaranteeing no loss, permitting duplicates.

**Availability** — The fraction of time a system is usable, often expressed in nines.

**Back-pressure** — A mechanism that slows producers when consumers cannot keep up.

**Bounded context** — A boundary inside which a domain model and its vocabulary are
consistent (Domain-Driven Design).

**Cache-aside** — A read strategy where the application checks the cache, loads from the
source on a miss, and populates the cache.

**CAP theorem** — During a network partition a distributed system must sacrifice either
linearizable consistency or availability.

**Circuit breaker** — A resilience pattern that stops calling a failing dependency after a
threshold, probing periodically to recover.

**Cohesion** — The degree to which the responsibilities inside a module belong together.

**Composition** — A "has-a" relationship where the part's lifetime is bound to the whole.

**Consistency (distributed)** — A guarantee about how replicas agree; see *eventual*,
*causal*, *linearizable*.

**Coupling** — The degree to which one module depends on another's details.

**CRUD** — Create, Read, Update, Delete; the basic persistence operations.

**Denormalisation** — Deliberately duplicating data to avoid joins, at the cost of update
complexity.

**Dependency inversion** — Depending on abstractions owned by high-level policy rather than
on concrete low-level implementations.

**Dependency injection** — Supplying an object's dependencies from outside rather than
constructing them internally.

**Deployment diagram** — A UML diagram showing nodes and the artefacts that run on them.

**Design pattern** — A named, reusable solution to a recurring design problem in a context,
with documented consequences.

**DRY** — Don't Repeat Yourself: one authoritative representation of each piece of
knowledge.

**Eventual consistency** — Replicas converge to the same value once writes stop.

**Exactly-once** — End-to-end delivery guarantee that is not achievable across a network;
approximated with at-least-once delivery plus idempotent consumers.

**Facade** — A simplified interface over a subsystem.

**Fencing token** — A monotonically increasing token attached to writes so that storage can
reject writes from a superseded leader.

**Flaky test** — A test whose result changes without code changes; always a defect.

**Functional requirement** — A behaviour the system must perform.

**Hexagonal architecture** — Ports-and-adapters: the domain at the centre, all I/O behind
interfaces the domain owns.

**Idempotent** — An operation where repeating it has the same effect as performing it once.

**Immutable** — Unable to be changed after construction; safe to share.

**Integration test** — A test exercising multiple modules together with realistic
dependencies.

**JWT** — JSON Web Token: a signed set of claims; signed, not encrypted.

**LCOM** — Lack of Cohesion of Methods, a metric estimating how little a class's methods
share state.

**Linearizability** — The strongest common consistency model: each operation appears to take
effect atomically at a single instant in real-time order.

**Little's Law** — `concurrency = throughput × latency` for a stable system.

**Load shedding** — Deliberately rejecting work (e.g. HTTP 429) to protect a system under
overload.

**Mock** — A test double that records interactions and allows assertions about them.

**Modular monolith** — A single deployable with strong internal module boundaries.

**Mutual exclusion** — Guaranteeing that only one actor is in a critical section at a time.

**N+1 query** — A performance defect where one query yields N further queries.

**Non-functional requirement** — A quality the system must exhibit, with a measure.

**Normalisation** — Structuring relational data to avoid redundancy and update anomalies.

**Observer** — A pattern where subjects notify registered listeners of state changes.

**OpenAPI** — A machine-readable specification of an HTTP API.

**Optimistic concurrency** — Detecting conflicting writes with a version check rather than
locking, and retrying on conflict.

**Outbox** — A table written in the same transaction as a state change, from which a worker
publishes events reliably.

**p99** — The 99th percentile of a latency distribution; the tail users complain about.

**Pagination** — Returning a bounded slice of a collection, by offset or cursor.

**Partition (data)** — Splitting one logical table into pieces within a database.

**Partition (network)** — A failure where nodes cannot exchange messages.

**Partial failure** — The defining property of distributed systems: some parts fail while
others continue.

**Port** — An interface owned by the domain that an adapter implements.

**Postcondition** — A condition guaranteed on return from an operation.

**Precondition** — A condition the caller must satisfy before an operation.

**Problem details** — RFC 9457 machine-readable HTTP error payload.

**Quorum** — With N replicas, writes to W and reads from R overlap when `R + W > N`.

**Rate limiting** — Bounding how many requests a client may make in a period.

**Refactoring** — Restructuring code without changing observable behaviour.

**Replica** — A copy of a dataset on another node, used for availability or read scaling.

**Replication lag** — The delay between a write on the leader and its visibility on a
follower.

**Repository** — A boundary that mediates between the domain and persistence.

**REST** — An architectural style for network APIs based on resources, uniform interfaces,
statelessness and cacheability.

**RTO / RPO** — Recovery time objective (how long you may be down) and recovery point
objective (how much data you may lose).

**Saga** — A sequence of local transactions with compensating actions replacing a
distributed transaction.

**Scalability** — The ability to maintain performance as load increases.

**Sharding** — Splitting data across independent nodes by a shard key.

**Singleton** — A pattern guaranteeing one instance of a type.

**SLO** — Service level objective: a target for a measurable service-level indicator.

**SOLID** — Five design principles: single responsibility, open/closed, Liskov substitution,
interface segregation, dependency inversion.

**Stub** — A test double returning canned data.

**TDD** — Test-driven development: write a failing test, make it pass, then refactor.

**Technical debt** — The future cost of a shortcut taken today.

**Test double** — Any stand-in for a real dependency in a test.

**Throughput** — Work completed per unit time.

**Token bucket** — A rate-limiting algorithm with a burst capacity and a refill rate.

**UML** — Unified Modeling Language, a standard notation for software models.

**Unit test** — A test of one unit of behaviour with no I/O or network.

**Use case** — A goal a user achieves with the system, expressed as actor + goal.

**Vertical scaling** — Increasing the capacity of a single machine.

**Write-through / write-behind** — Cache write strategies that update the cache and the
store synchronously, or flush asynchronously.

**YAGNI** — You Aren't Gonna Need It: do not build for speculative requirements.
