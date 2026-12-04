# Integrated Lab 1 — OOP + SOLID + Design Patterns

**Modules:** 02, 03, 04 · **Time:** 4 hours · **Weight:** 10 marks (of the integrated set)

## Objectives

Integrate the three design modules on one non-trivial problem: model it with objects, keep it
SOLID, and use patterns only where they earn their place.

## Scenario

A **subscription billing engine** for a university's continuing-education courses. Rules:

- Plans: monthly, annual, and "per-course".
- Discounts: student 10 %, staff 20 %, early-bird 15 % (stacking rules are yours to define —
  document them).
- Invoices are generated monthly; a failed charge retries three times with backoff.
- Payments go through a provider with an awkward interface:
  `charge_customer(customer_token, amount_cents, currency, idempotency_key)` returning a dict
  with `status` in `{"ok", "declined", "error"}`.
- A subscription can be paused, resumed or cancelled; cancellation at period end must not stop
  the current period.
- Every state change must be recorded for audit.

## Tasks

### Task 1 — Domain model (2 marks)

Classes with invariants enforced inside them: `Plan`, `Subscription` (state machine),
`Invoice`, `Money` (immutable, integer minor units), `Discount`. Show the state machine in a
small diagram and name the events. **No framework imports in the domain.**

### Task 2 — Apply SOLID (3 marks)

For each principle, name one specific place in *your* code where you applied it and one place
where you deliberately did **not**:

| Principle | Applied where | Deliberately not applied, and why |
|---|---|---|
| SRP | | |
| OCP | | |
| LSP | | |
| ISP | | |
| DIP | | |

The "not applied" column is marked: a student who claims to apply all five everywhere has not
understood the costs.

### Task 3 — Patterns with justification (3 marks)

Use at least three patterns, each justified by a variation point you can name:

- a **Strategy** or **State** for discount or subscription lifecycle;
- an **Adapter** for the payment provider;
- a **Decorator** for retry, or a **Chain of Responsibility** for validation.

For each: the problem, the implementation, the alternative, and the cost. Add one pattern you
considered and rejected.

### Task 4 — Payment correctness (2 marks)

The provider can decline or error, and the network can time out. Implement:

- an idempotency key per invoice attempt (stable across retries, unique per invoice);
- retry with exponential backoff and jitter, maximum three attempts;
- a clear invoice state for each outcome;
- a test proving a replayed charge does not double-charge.

## Expected results

| Check | Expected |
|---|---|
| Invariants | `Money` rejects negative and mixed currency; `Subscription` rejects illegal transitions |
| Patterns | ≥ 3, each with a named variation point and cost |
| Provider adapter | domain has no provider-specific types |
| Retry | backoff with jitter; exactly three attempts; final state recorded |
| Double charge | impossible by test, not by claim |

## Testing instructions

```bash
pytest -q
pytest -q tests/test_payment.py -k idempotent
```

Use a fake provider that can be scripted to `declined`, `error`, `timeout` and `ok`. No network
calls in tests.

## Deliverables

`src/` (domain, adapters, services), `tests/`, `design.md` (SOLID table + pattern
justifications), `state-machine.mmd`.

## Assessment criteria

| Criterion | Marks |
|---|---|
| Domain invariants and state machine | 2 |
| SOLID table with honest "not applied" entries | 3 |
| Three justified patterns + one rejected | 3 |
| Payment idempotency and retry proven by tests | 2 |

## Extension activities

1. Add proration for mid-period plan changes and show which classes changed.
2. Replace the retry decorator with a queue-based retry and compare failure visibility.
3. Introduce a second payment provider and prove the domain did not change.
