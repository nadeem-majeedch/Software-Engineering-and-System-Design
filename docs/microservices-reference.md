# Microservices Reference

## 1. The honest framing

Microservices are an **organisational scaling technique** that trades operational
complexity for independent deployment. They are not a performance technique (they add
network hops), not a code-quality technique (a bad monolith becomes a bad distributed
system), and not a default.

**Choose microservices when** independent deployment, independent scaling, or team
autonomy are the binding constraints. **Choose a modular monolith when** they are not —
which is most of the time, including most course projects.

Costs you are accepting: network partitions, partial failure, distributed transactions,
version skew, duplicated infrastructure, harder local development, and a mandatory
investment in observability.

## 2. Decomposition

| Approach | Basis | Notes |
|---|---|---|
| Business capability | what the business does (orders, inventory) | best default |
| Bounded context (DDD) | where a model's meaning is consistent | aligns with language |
| Subdomain | core / supporting / generic | invest in core only |
| By noun (entity) | one service per table | **anti-pattern**: chatty, anaemic |
| By layer | UI service, logic service, data service | **anti-pattern**: coupling remains |

**The boundary test:** can you change this service's internals and deploy without touching
another service's code? If not, the boundary is wrong — or you do not have services, you
have a distributed monolith.

## 3. Communication

| Style | Use for | Failure mode |
|---|---|---|
| Synchronous HTTP/gRPC | queries needing an immediate answer | cascading failure, latency addition |
| Asynchronous messaging | commands/events, fan-out, buffering | eventual consistency, duplicates |

Rules of thumb:

- **Queries** may be synchronous; **commands** that change state should often be async.
- Every synchronous call needs a **timeout**, a **retry with jitter and a budget**, and a
  **circuit breaker**.
- Consumers must be **idempotent**; producers must be able to retry safely.
- Prefer **events** (`OrderPlaced`) over RPC chains for side effects (email, analytics).

## 4. Data

**Database per service** is the defining constraint: no service reads another's tables.
Sharing a database re-couples everything and blocks independent deployment.

| Problem | Pattern |
|---|---|
| Need data owned by another service | API call, cached read model, or event-carried state |
| Multi-service transaction | saga (choreography or orchestration) with compensations |
| Consistency across services | eventual consistency + explicit UX ("processing") |
| Reporting across services | event stream into a warehouse, or a read model |

**Saga, in one paragraph.** Each step has a compensating action. `reserve stock →
authorise payment → confirm order`; if payment fails, release stock. Every step is
idempotent and every compensation is retried until it succeeds, because a compensation can
itself fail. Eventual consistency is visible to the user as a state (`PENDING`) — hiding it
produces "why was I charged twice?" support tickets.

## 5. Resilience patterns

| Pattern | Protects against | Cost |
|---|---|---|
| Timeout | waiting forever on a hung dependency | premature failure if set too tight |
| Retry + exponential backoff + jitter | transient blips | retry storms without jitter and a budget |
| Circuit breaker | hammering a failing dependency | false opens; needs a half-open probe |
| Bulkhead | one dependency exhausting all workers | wasted capacity |
| Load shedding (429) | overload collapse | some users refused |
| Idempotency key | duplicate side effects from retries | storage and a lookup |
| Outbox | lost events between commit and publish | a table and a worker |
| Dead-letter queue | poison messages blocking a queue | operational process to drain it |

## 6. Gateway and platform

An **API gateway** handles cross-cutting concerns at the edge: TLS, routing, authentication,
rate limiting, request logging, response aggregation (use sparingly). It should not become
a second business layer — "orchestration in the gateway" is a distributed monolith with
extra steps.

**Service discovery** answers "where is inventory now?" — DNS, a registry, or the platform's
load balancer. **Configuration** belongs in the environment, never in the image.
**Secrets** belong in a secret manager, never in git.

## 7. Observability

| Signal | Question | Minimum implementation |
|---|---|---|
| Logs | what happened in this request? | structured JSON + correlation id |
| Metrics | how is the system behaving? | RED (rate, errors, duration) per endpoint |
| Traces | where did the time go? | one trace id across services |
| Health | is this instance usable? | `/healthz` (live), `/readyz` (deps) |

**Without a correlation id and traces, debugging a microservice incident is guesswork.**
This is the cost that teams most often fail to budget for.

## 8. Security

- Authenticate at the edge; propagate a **short-lived token** with scopes, not the user's
  password or a long-lived key.
- **Authorise per service** for its own resources — a gateway check is not enough.
- Service-to-service: mTLS or signed tokens; never "internal network means trusted".
- Least privilege for each service's database credentials.
- Validate every payload at every boundary: an internal caller can be compromised.

## 9. Testing strategy

| Level | What | Tooling |
|---|---|---|
| Unit | domain logic | pytest |
| Contract | provider/consumer agreement | Pact, or schema tests |
| Integration | service + real dependencies | containers or test doubles |
| End-to-end | a business scenario | a few, not hundreds |

**Contract tests replace most end-to-end tests.** They catch the failure that actually
happens in microservices — a changed field — without the flakiness of a full environment.

## 10. Migration from a monolith

1. **Modularise first** inside the monolith (clear modules, no cross-module SQL).
2. Pick the **seam with the least shared data** and the clearest business boundary.
3. Extract it behind an API; keep the monolith as the caller.
4. Move the data; run both paths in parallel; compare results.
5. Delete the old path only after a stable period.
6. Repeat. If step 1 was skipped, stop and do it.

**The strangler pattern** is this process: a facade routes to old or new, gradually.

## 11. The course demo (Module 10)

`examples/microservices/` implements product, order, inventory and payment-simulator
services with a gateway, in process and over HTTP, plus a saga with compensation, a circuit
breaker and idempotency keys. It runs **without Docker**, because a course must not require
infrastructure; the container files are provided as optional deployment artefacts.

## 12. Checklist before proposing microservices

- [ ] Can you name the bounded contexts and their data ownership?
- [ ] Is there a real constraint (team size, scaling, deploy cadence) that a monolith fails?
- [ ] Do you have tracing, centralised logs and per-service dashboards?
- [ ] Is every cross-service call idempotent and timed out?
- [ ] Do you have a saga and compensations for each multi-step business flow?
- [ ] Can one developer run the whole system locally?
- [ ] Have you written the ADR that records why, and what you gave up?
