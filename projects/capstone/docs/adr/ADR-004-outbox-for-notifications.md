# ADR-004: Publish notifications through an outbox (planned, M4)

## Status

Proposed — specified here, not implemented in the reference subset. The reference uses an
in-process observer and `README.md` §7 states this limitation.

## Context

When a grade is recorded, the student must be notified. Sending email inside the request
would make grade recording depend on an SMTP server: a slow mail server raises p95 latency,
and a failure would either roll back a legitimate grade or be silently lost.

Publishing to a queue after committing has a different defect: the process can crash between
the commit and the publish, so the grade exists and the notification never happens. Module 11
shows the mirror-image bug (recording the dedupe key after the effect, so a redelivery applies
it twice).

## Decision

Write the event into an `outbox` table **in the same transaction** as the grade:

```sql
CREATE TABLE outbox (
    id           INTEGER PRIMARY KEY AUTOINCREMENT,
    event        TEXT NOT NULL,
    payload      TEXT NOT NULL,
    created_at   TEXT NOT NULL,
    published_at TEXT
);
```

A worker polls unpublished rows, delivers them idempotently (the event id is the dedupe key
for the consumer), and stamps `published_at`. Delivery is at-least-once; consumers must
deduplicate.

## Consequences

**Positive**

- No event is lost: the event is durable exactly when the state change is.
- Grade recording never depends on the mail server's latency or availability.
- Retries are safe and observable; the backlog is visible (`COUNT(*) WHERE published_at IS NULL`).

**Negative**

- An extra table, a worker process and a polling interval: publication is delayed by up to
  one poll (seconds), which must be reflected in the UI wording.
- The worker must be idempotent and monitored; a stuck worker silently stops notifications
  while everything else looks healthy — this needs an age-of-oldest-row alarm.
- Polling adds load; a production system would use `LISTEN/NOTIFY` or a CDC stream.

## Alternatives considered

1. **Publish inside the request.** Simplest, but couples latency and failure to the email
   provider and can lose events on crash after commit.
2. **Publish after commit without an outbox.** Loses events in the crash window; the failure is
   invisible because the API returned 200.
3. **Two-phase commit with the broker.** Not supported by typical brokers and queues, and
   reintroduces the coordinator that sagas exist to avoid.
