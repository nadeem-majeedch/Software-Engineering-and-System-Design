# Lab 10 — An E-commerce Saga with Compensation

**Module:** 10 · **Time:** 3.5 hours · **Weight:** 10 marks

## Objectives

1. Decompose a domain into services with clear data ownership.
2. Implement a saga with compensations and idempotent steps.
3. Add a circuit breaker and timeouts to a synchronous dependency.
4. Explain the operational cost of the design you built.

## Background

Build a minimal order flow across four services:

| Service | Owns | API |
|---|---|---|
| product | catalogue | `GET /products/{sku}` |
| inventory | stock | `POST /reservations`, `DELETE /reservations/{id}` |
| payment (simulated) | payments | `POST /payments`, `POST /payments/{id}/refund` |
| order | orders + saga state | `POST /orders`, `GET /orders/{id}` |

Flow: `create order → reserve stock → take payment → confirm`. If payment fails, release the
reservation. If the reservation fails, do not charge.

**No real payment processing.** The payment service simulates success/failure and may be told
to fail, which is how you test the compensation path.

## Required tools

- Python 3.10+, `fastapi`, `httpx`, `pytest`. Docker is **optional**.
- Notebook `notebooks/SE10_Microservices.ipynb`.
- Reference implementation to compare against: `examples/microservices/`.

## Tasks

### Task 1 — Decomposition memo (2 marks)

For each service, state: what data it owns, what it must never read directly, and which
business capability it represents. Then state one thing that is **harder** because you split
these four apart rather than writing one module. (If you cannot name one, you have not
thought about it.)

### Task 2 — Reserve and release (2 marks)

Implement inventory reservation with:

- an idempotency key so a retried reservation does not reserve twice;
- a conditional update so stock never goes negative;
- a release endpoint that is safe to call twice.

**Acceptance:** 40 concurrent attempts on a stock of 10 result in exactly 10 reservations and
`available == 0`.

### Task 3 — The saga (3 marks)

Implement the order saga with an explicit state machine:
`pending → reserved → paid → confirmed`, plus `cancelled`.

- On payment failure: release the reservation, set `cancelled`, and record why.
- Every step idempotent by `Idempotency-Key`.
- Expose the saga state via `GET /orders/{id}` so the client sees `pending` rather than
  waiting forever.

**Acceptance:** a forced payment failure leaves stock released and the order `cancelled`; a
replayed request creates no second order.

### Task 4 — Resilience (2 marks)

1. Add a timeout to the payment call (e.g. 300 ms) and a circuit breaker that opens after
   three consecutive failures and half-opens after 5 s.
2. Demonstrate: with payment forced to fail, the breaker opens, subsequent orders fail fast
   with a clear problem response, and the system recovers after the probe succeeds.

### Task 5 — Operational honesty (1 mark)

Write `OPERATIONS.md`: what you would need to run this in production that you do **not** have
(centralised logs, traces, service discovery, secret management, per-service databases,
dashboards), and the first alert you would create.

## Expected results

| Check | Expected |
|---|---|
| Concurrent reservations | exactly `capacity` succeed; no negative stock |
| Payment failure | reservation released; order `cancelled` with a reason |
| Replay of the same request | same order id; no duplicate effect |
| Timeout | request fails within the budget, not after 30 s |
| Breaker | opens after 3 failures; recovers after a successful probe |
| Saga state visible | `GET /orders/{id}` shows intermediate states |

## Testing instructions

```bash
pytest -q tests/
python examples/microservices/run_demo.py     # reference flow, no Docker
```

Test the **failure** paths first: they are the reason the pattern exists. Include a test that
runs the saga twice with the same idempotency key and asserts a single order and a single
charge.

## Deliverables

- `services/` with the four services and a gateway or router.
- `tests/` covering capacity, compensation, idempotency, timeout and breaker.
- `DECOMPOSITION.md`, `OPERATIONS.md`.
- Optional: `docker-compose.yml` (not required for marking).

## Assessment criteria

| Criterion | Marks |
|---|---|
| Decomposition with data ownership and a named cost | 2 |
| Reservation correctness under concurrency | 2 |
| Saga with compensation, idempotency and visible state | 3 |
| Timeout + breaker demonstrated in both directions | 2 |
| Operational gap analysis specific and realistic | 1 |

## Extension activities

1. Replace the synchronous payment call with an event and a callback; compare the UX and the
   failure handling.
2. Add an outbox so a "order confirmed" event cannot be lost between commit and publish.
3. Add a second consumer of the order event (email) and show that a slow consumer does not
   slow checkout.
