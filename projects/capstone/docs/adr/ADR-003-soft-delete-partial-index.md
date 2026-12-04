# ADR-003: Soft-delete enrolments with a partial unique index

## Status

Accepted (2026-11-09)

## Context

Dropping a course must not erase history: the registrar reports on drop rates, and a dispute
may require proving when a student withdrew. So `DELETE` is replaced by
`status = 'dropped'`.

The first implementation used `UNIQUE(student_id, section_id)`. That produced a defect found
during the capstone notebook: after a drop, the seat was freed (occupancy fell) but the
student could not re-enrol, because the unique constraint is blind to `status` — the dropped
row still occupies the pair. The notebook demonstrates this failure rather than hiding it.

## Decision

Keep the row and scope the uniqueness to live enrolments:

```sql
CREATE UNIQUE INDEX one_active_enrolment
    ON enrolment (student_id, section_id)
    WHERE status = 'active';
```

## Consequences

**Positive**

- Re-enrolment after a drop works, and a duplicate *active* enrolment is still impossible.
- History is preserved: drop rate, timing and audit are queryable.
- The rule lives in the schema, so every client is subject to it.

**Negative**

- Every query that means "current enrolments" must filter `status = 'active'`; forgetting the
  filter silently double-counts occupancy. Mitigation: occupancy is computed by a single
  repository function, and a test asserts it after a drop.
- Partial indexes are supported by SQLite and PostgreSQL but not by every database; a port to
  one without them would need an application-level check plus a full unique index on a
  generated "active key" column.
- Rows accumulate; a retention policy is needed eventually.

## Alternatives considered

1. **Hard delete plus an audit table.** Preserves history of the *event* but loses the state
   needed to answer "was this student ever enrolled in this section?" without reconstructing
   it from events.
2. **`UNIQUE(student_id, section_id, attempt)`** with an incrementing attempt number. Works,
   but every insert must compute the next attempt, and the constraint no longer expresses
   "at most one active enrolment".
3. **No constraint, application check only.** Reintroduces the race that ADR-002 exists to
   remove.
