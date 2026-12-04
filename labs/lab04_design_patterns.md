# Lab 04 — Design Patterns in a Notification Pipeline

**Module:** 04 · **Time:** 3 hours · **Weight:** 10 marks

## Objectives

1. Select patterns from a stated problem rather than from a list of names.
2. Implement creational, structural and behavioural patterns in idiomatic Python.
3. Distinguish the pairs students confuse (Factory Method/Abstract Factory,
   Strategy/State, Adapter/Decorator).
4. State the cost and the failure mode of each pattern used.

## Background

A university sends notifications to students and staff through several channels (email,
SMS, in-app). Requirements:

- Channels are configured per notification type and can change without redeploying rules.
- Some channels are rate-limited or unavailable; failures must not lose the notification.
- All outgoing notifications must be logged, and some must be retried.
- A "digest" channel batches several notifications into one message.
- Future channels (e.g. push) must be addable without editing existing channel code.

## Required tools

- Python 3.10+, `pytest`.
- Notebook `SE04_Design_Patterns.ipynb`.

## Starter code

```python
from dataclasses import dataclass


@dataclass(frozen=True)
class Notification:
    recipient: str
    kind: str          # "grade_published", "seat_opened", ...
    body: str


class Channel:
    def send(self, n: Notification) -> None:
        raise NotImplementedError
```

## Tasks

### Task 1 — Creational: choose deliberately (2 marks)

Implement channel construction so that a channel name maps to an implementation, and adding
`PushChannel` requires no edit to the factory's logic (a registry). Then answer: is this
Factory Method or Abstract Factory, and what would make it the other one? **One paragraph,
no more.**

### Task 2 — Structural: decorator chain (2 marks)

Implement `LoggedChannel`, `RetryingChannel` and `RateLimitedChannel` as decorators around
any `Channel`. Compose them so retries happen *inside* logging (each attempt logged) and
rate limiting happens *outside* retries. Prove the ordering with a fake channel that records
calls, and explain why the reverse order would be wrong.

### Task 3 — Behavioural: Strategy vs State (2 marks)

Implement channel *selection* as a Strategy (`select(notification) -> list[Channel]`) using
a rule table. Then implement a `DeliveryAttempt` whose behaviour changes with its own status
(`pending → sending → failed → delivered`). In ≤ 100 words, state which of the two is State
and why the other is not.

### Task 4 — Adapter and composite (2 marks)

1. Wrap a third-party SMS SDK (simulate it with a class whose method is
   `dispatch_message(to, text, sender_id)`) in an `SmsChannel` adapter.
2. Implement `DigestChannel` as a composite that collects notifications and sends one
   combined message on `flush()`. Handle the empty case explicitly.

### Task 5 — Cost analysis (2 marks)

For each pattern you used, complete the table:

| Pattern | Problem it solved here | Alternative without it | Cost introduced |
|---|---|---|---|

Then identify **one pattern you deliberately did not use** and say why the simpler code is
better for this codebase.

## Expected results

| Check | Expected |
|---|---|
| Registry | `add("push", PushChannel)` works without editing factory code |
| Decorator order | one log line per attempt; rate limit rejects before any attempt |
| Strategy | grade notifications go to email+in-app; seat notifications to SMS |
| Adapter | SDK signature mismatch hidden; channel interface unchanged |
| Digest | three notifications produce one message; zero produce none |
| Tests | pass; the fake channel records exact call order |

## Testing instructions

```bash
pytest -q tests/test_channels.py
```

Use a `RecordingChannel` test double that appends `(channel_name, notification_id)` to a
list. Assert on the **sequence**, not just the count — order is the thing decorators get
wrong.

## Deliverables

- `notifications/` package with channels, decorators, strategy and digest.
- `tests/` with ≥ 12 tests including decorator ordering and the empty-digest case.
- `pattern-decisions.md` with the cost table and the rejected-pattern paragraph.

## Assessment criteria

| Criterion | Marks |
|---|---|
| Creational design extensible without edits | 2 |
| Decorator order correct and justified | 2 |
| Strategy/State distinction accurate | 2 |
| Adapter/Composite correct including edge cases | 2 |
| Costs and a rejected pattern reported honestly | 2 |

## Extension activities

1. Add a `CircuitBreakerChannel` decorator with a half-open probe; test the transition.
2. Make `DigestChannel` flush on a size threshold *or* a timer, with an injected clock.
3. Replace the registry with entry-point plugins and discuss what you gained and lost for a
   course project.
