# Integrated Lab 3 — FastAPI + Database + Testing

**Modules:** 06, 07, 08 · **Time:** 5 hours · **Weight:** 10 marks (of the integrated set)

## Objectives

Deliver a working service whose behaviour is *demonstrated* by an automated suite: HTTP
semantics, persistence integrity, and tests that would catch a real regression.

## Scenario

Build the **section booking API** for a sports centre: members book courts for one-hour slots.
Rules:

- A court has opening hours; bookings are hourly and cannot overlap on the same court.
- A member may hold at most three future bookings.
- Cancelling more than 24 hours before the start is free; later cancellations cost a fee.
- Staff can close a court for maintenance, which cancels affected bookings and refunds fees.

## Tasks

### Task 1 — Schema and constraints (2 marks)

Tables: `member`, `court`, `booking`, `closure`, `fee`. Enforce non-overlap **in the
database** — for example a unique index on `(court_id, starts_at)` plus a rule that bookings
are exactly one hour (or an exclusion constraint if you use PostgreSQL). Explain why an
application check alone cannot guarantee it.

**Acceptance:** two concurrent inserts for the same court and hour produce exactly one
booking.

### Task 2 — API (2 marks)

Endpoints: list courts with availability for a date, create booking, cancel booking, staff
closure. Correct statuses: 201 + `Location`, 409 for a taken slot, 422 for a bad time, 403 for
a member calling staff routes, 401 without a token. Errors as problem+json.

### Task 3 — Business rules (2 marks)

- three-future-booking limit;
- cancellation fee computed from the time to start, using an **injected clock**;
- closure cancels affected bookings and records a refund for each.

**Acceptance:** the fee test runs at three times (48 h, 25 h, 23 h) with an injected clock and
no `datetime.now()` in the logic.

### Task 4 — Test suite (3 marks)

Write ≥ 20 tests across three layers:

| Layer | Examples |
|---|---|
| domain | fee boundaries, three-booking limit, closure effects |
| repository | non-overlap constraint, cancellation state |
| HTTP | status codes, auth matrix, problem+json shape |

Include one **regression test** for a bug you actually introduced and fixed during development,
with a comment naming the bug.

### Task 5 — Coverage and honesty (1 mark)

Report coverage per layer, name the three least-covered behaviours, and state which of them you
deliberately left untested and why. "100 % coverage" without this analysis earns 0 for Task 5.

## Expected results

| Check | Expected |
|---|---|
| Overlap | one booking survives two concurrent inserts |
| Fee | 0 at 48 h, 0 at 25 h, fee at 23 h (state your rule) |
| Limit | fourth future booking → 409 |
| Closure | affected bookings cancelled + refund rows |
| Auth matrix | 401/403 cases asserted |
| Coverage | reported with an honest gap analysis |

## Testing instructions

```bash
pytest -q
pytest --cov=app --cov-report=term-missing
```

Run the suite twice in a row and once with `-p no:randomly`: results must be identical. Use a
function-scoped database fixture; no test may depend on another's data.

## Deliverables

Code, tests, `README.md`, `coverage.md`, and `constraints.md` explaining the database-level
guarantees you rely on and what would break on a different database.

## Assessment criteria

| Criterion | Marks |
|---|---|
| Constraints enforce the rule at the database level | 2 |
| API semantics and error shape correct | 2 |
| Business rules correct with injected clock | 2 |
| ≥ 20 meaningful tests across three layers | 3 |
| Coverage reported with a real gap analysis | 1 |

## Extension activities

1. Add recurring bookings with a conflict report ("these 4 weeks cannot be booked").
2. Add an idempotency key to booking creation and prove a retry creates one booking.
3. Swap SQLite for PostgreSQL, run the suite, and document what changed (this is where an
   exclusion constraint becomes available).
