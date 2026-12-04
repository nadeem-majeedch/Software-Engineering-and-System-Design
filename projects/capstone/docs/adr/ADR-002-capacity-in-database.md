# ADR-002: Enforce section capacity in the database transaction

## Status

Accepted (2026-11-02), **amended 2026-12-04 (Phase 7 audit)** — see "Amendment" at the end.
The original text described transactions the reference code did not implement.

## Context

NFR-1 requires that 2 000 students can enrol concurrently during registration week and that
no section is oversold. The naive implementation reads the current count, compares it with
capacity, and inserts:

```python
if active_count(section_id) >= section.capacity:
    raise Conflict("section is full")
insert_enrolment(...)
```

Two requests can both read `count = capacity - 1` before either inserts, so both succeed and
the section is oversold. Module 11 demonstrates the same defect in a stock counter: 16 units
sold from a stock of 10.

## Decision

Enforce the rule inside the database transaction:

1. `UNIQUE(student_id, section_id) WHERE status = 'active'` prevents duplicate active
   enrolments (and permits re-enrolment after a drop).
2. The capacity check and the insert run in the same transaction, so a concurrent insert
   either sees the committed count or blocks on the row.
3. The repository catches `sqlite3.IntegrityError` and raises a domain `Conflict`, which the
   API maps to 409.

## Consequences

**Positive**

- Correct under concurrent writers, with no application-level locking.
- The rule is expressed where the data lives, so a second client (a batch importer, a CLI)
  cannot bypass it.
- The failure is a clear 409, not a 500.

**Negative**

- Every enrolment now needs a transaction, so the write path cannot be trivially batched.
- Contention on one hot section row raises p95 latency during registration week; the
  mitigation (queue per section) is out of scope for this milestone and is documented as a
  limitation.
- The check-then-insert still relies on the transaction isolation level; with SQLite's
  default serialised writes this is sound, but a move to a database with weaker isolation
  would require `SELECT ... FOR UPDATE` or a conditional `INSERT ... SELECT`.

## Alternatives considered

1. **Application mutex.** Fails across processes and replicas; a single-process lock gives a
   false sense of safety.
2. **Optimistic version on the section row with retries.** Correct, but under 2 000
   concurrent attempts the retry storm is worse than serialising on the row.
3. **Queue per section.** Correct and best UX at scale, but adds infrastructure the faculty
   cannot operate; recorded as the next step if the peak grows.

## Amendment (2026-12-04, Phase 7 audit)

An independent audit of `projects/capstone/app.py` found that the *implementation* did not
match the decision above: it read the active count, compared it with capacity in Python, and
then inserted — two separate statements in autocommit mode. Eight concurrent enrolments
against a section of capacity 2 produced three successes. The positive consequence claimed
above ("correct under concurrent writers, with no application-level locking") was therefore
false for the reference code, while remaining true of the final design.

Corrected implementation: a single conditional statement, so the decision and the write are
one atomic step and no window exists between them.

```sql
INSERT INTO enrolment (enrolment_id, student_id, section_id, status, created_at)
SELECT ?, ?, ?, 'active', ?
WHERE (SELECT COUNT(*) FROM enrolment
       WHERE section_id = ? AND status = 'active')
      < (SELECT capacity FROM section WHERE section_id = ?)
  AND (SELECT COUNT(*) FROM enrolment
       WHERE student_id = ? AND status = 'active') < ?
```

A zero row count means "full" or "over the enrolment limit" and maps to 409. This is the
`INSERT ... SELECT` alternative this ADR already named for databases with weaker isolation;
on SQLite it is also the simplest correct form.

The reference additionally serialises statements on its single in-memory connection with a
lock, because the Python driver forbids concurrent use of one connection. That lock is not
what prevents overselling — remove it and the conditional insert still holds — and a
PostgreSQL deployment would use per-request connections, keeping this ADR's original intent.

Regression test: `tests/test_capstone.py::test_concurrent_enrolment_cannot_exceed_capacity`.
