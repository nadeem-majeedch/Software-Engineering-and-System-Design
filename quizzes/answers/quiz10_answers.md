# Quiz 10 — Answer Key (instructor only)

## Part A

| Q | Answer | Why |
|---|---|---|
| 1 | **b** | Organisational scaling: independent deploy/scale. |
| 2 | **b** | Ownership of data; no shared tables. |
| 3 | **b** | 2PC is impractical across services; compensations instead. |
| 4 | **b** | It can fail and be retried; it must be safe to repeat. |
| 5 | **b** | Stops hammering a failing dependency. |
| 6 | **b** | Retried state-changing requests. |
| 7 | **b** | Independent evolution. |
| 8 | **b** | Atomic state change + event publication. |
| 9 | **b** | Orchestration in the gateway re-couples everything. |
| 10 | **b** | Detects interface drift cheaply. |

## Part B — Model answers

**B1.** Say **no, not now** — modularise the monolith instead. Conditions to change: (a) one
capability has a genuinely different scaling profile (e.g. image processing) and dominates
resource use; (b) a separate team must deploy on its own cadence and the boundary is already clean
in the code. Also change if a regulatory requirement forces isolation. Full marks for naming the
costs (observability, distributed transactions, local development).

**B2.** Compensations, in reverse order: refund the payment (must be idempotent, keyed to the
payment id), then release the stock reservation, then mark the order `cancelled` with a reason. If
the refund itself fails, retry until it succeeds and page an operator — never mark the order
cancelled silently. The customer sees `PAYMENT_TAKEN → CANCELLING → REFUNDED/CANCELLED`, with an
explicit message; never a spinner that hides a charge.

**B3.** Without a timeout, threads/connections to the dependency pile up, the caller's own latency
rises, its callers retry, and the failure propagates upstream until the pool is exhausted — a
cascading failure. Mechanisms: (1) a timeout budget on the call so resources are released; (2) a
circuit breaker (with retries limited by a budget and jitter) so the caller fails fast while the
dependency recovers. Bulkheads and load shedding are supporting mechanisms.

**B4.** Consequences: (a) the services are now coupled through a schema — any migration breaks the
reader, so independent deployment is lost; (b) ownership is unclear and consistency assumptions
differ (the reader may see uncommitted or half-migrated data). Change: expose the data through the
product service's API, or subscribe to product events and keep a local read model; add caching at
the reader for speed.

**B5.** It means the user may briefly see a state that is not yet final (order placed but not
confirmed; stock reserved but not committed). Rule: make the intermediate state **visible and
distinct** (`PENDING`, "confirming…"), give an expectation ("usually within a few seconds"), and
never show a success message before the state is durable; provide a way to see the final outcome.
