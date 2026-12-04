# Integrated Lab 4 — Microservices + Communication + Deployment

**Modules:** 10, 11, 08 · **Time:** 5 hours · **Weight:** 10 marks (of the integrated set)

## Objectives

Build a small distributed system with both synchronous and asynchronous communication, prove its
failure behaviour, and package it reproducibly.

## Scenario

A campus **event ticketing** system:

- `catalog` — events and seat inventory;
- `orders` — order lifecycle (a saga);
- `payments` — simulated provider;
- `notify` — sends confirmation emails (simulated, logs only);
- a gateway that routes and authenticates.

Flow: browse (sync) → place order (saga) → confirmation (async event) → notification.

## Tasks

### Task 1 — Contracts first (2 marks)

Write the API contract for each service (endpoints, payloads, status codes) and the **event
schemas** (`OrderPlaced`, `PaymentFailed`, `SeatReleased`) with required fields and a version
field. Explain how a consumer tolerates an added field (forward compatibility).

### Task 2 — Synchronous path (2 marks)

Implement gateway → orders → (catalog, payments) with:

- timeouts on every call;
- retries only for idempotent operations;
- a circuit breaker on `payments` with a documented threshold.

Show a request that fails fast (≤ 1 s) when `payments` is down, with a clear error.

### Task 3 — Asynchronous path (3 marks)

Publish `OrderPlaced` to an in-process queue (a thread-safe `queue.Queue` is enough) and have
`notify` consume it. Requirements:

- consumer is idempotent (dedupe on event id);
- a poisoned event goes to a dead-letter list rather than blocking the queue;
- the publisher does not block on the consumer (prove it: a slow consumer must not slow
  checkout), and the queue has a bounded size with a documented policy when full.

**Acceptance:** with `notify` paused, 20 orders still complete; when it resumes, exactly 20
notifications are sent once each.

### Task 4 — Failure demonstration (2 marks)

Produce a table of experiments you ran:

| Experiment | Expected | Observed |
|---|---|---|
| payments down | order fails fast, seat released | ? |
| catalog slow (2 s) | timeout, 503, no partial order | ? |
| duplicate order request | one order, one charge | ? |
| consumer crash mid-batch | no duplicate notification after restart | ? |

### Task 5 — Packaging (1 mark)

Provide a `docker-compose.yml` (or a `run_local.py` that starts every service on distinct
ports) and a `README.md` with exact commands. **Docker must be optional**: the marker may not
have it. Prove the local path works by pasting the real output of your run.

## Expected results

| Check | Expected |
|---|---|
| Fast failure | ≤ 1 s with a clear error when payments is down |
| Async decoupling | checkout unaffected by a paused consumer |
| Exactly-once effect | 20 orders → 20 notifications, no duplicates |
| Compensations | seat released on payment failure |
| Reproducibility | one command starts all services locally |

## Testing instructions

```bash
pytest -q
python run_local.py            # or: docker compose up
```

Record the actual terminal output in `README.md`. Do not paste output you did not observe — the
marking guide checks that the commands exist and the stated output is plausible and consistent
with the code.

## Deliverables

`services/`, `tests/`, `contracts.md` (APIs + event schemas), `experiments.md`,
`README.md`, and the compose or local-run script.

## Assessment criteria

| Criterion | Marks |
|---|---|
| Contracts and event schemas with versioning | 2 |
| Sync path with timeout, retry policy and breaker | 2 |
| Async path idempotent, bounded, dead-lettered | 3 |
| Failure experiments documented with observations | 2 |
| Packaging reproducible without Docker | 1 |

## Extension activities

1. Replace the in-process queue with a real broker and document what changes in failure
   handling (redelivery, ordering, offsets).
2. Add distributed tracing with a correlation id across all four services and show one trace.
3. Add a second notification channel and prove a failure there does not affect the first.
