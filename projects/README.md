# Projects

Two kinds of work live here: the **capstone kit** (the assessed project) and a set of **practice
briefs** for teams who want to build something else with the same skills.

## 1. Capstone kit — `projects/capstone/`

The assessed project: a University Management and Learning Platform.

| File | Purpose |
|---|---|
| `README.md` | problem statement, requirements, architecture, milestones, deliverables |
| `app.py` | a runnable reference subset (auth, sections, enrolment, grades, transcript) |
| `DEMO.md` | the exact commands a grader runs, with expected output |
| `docs/adr/` | four ADRs that match the code |

Run it:

```bash
uvicorn projects.capstone.app:app --reload
# then open http://127.0.0.1:8000/docs
```

The reference is a **starting point**, not the submission. The rubric
(`assessments/capstone_rubric.md`) rewards going beyond it: prerequisites, pagination, an outbox,
a proper test suite, and documentation that matches the code.

## 2. Practice briefs

Each brief is scoped to 3–5 weeks for a team of 2–3 and uses the full toolkit (requirements, design,
API, tests, docs). Pick one **only** if your instructor allows an alternative to the capstone.

### Brief A — Library lending and reservations

Members borrow copies, reserve unavailable titles, and pay fines. Requirements: exact money
arithmetic, fair reservation queue, audit trail for lost items, staff overrides with a reason.
Focus: domain modelling, invariants, queue fairness.

### Brief B — Campus room booking

Staff publish room schedules; students book slots; recurring bookings; closures cancel affected
bookings with refunds. Focus: time-zone handling, conflict detection at the database level,
idempotent booking, partial failures.

### Brief C — Course discussion forum

Threads, posts, moderation, notifications, search. Focus: pagination and cursors, authorisation per
object (moderator vs author), rate limiting, caching a hot thread list.

### Brief D — Assessment analytics dashboard

Ingest anonymised grade data; compute distributions, pass rates per course, and at-risk flags;
expose a read-only API with strict privacy controls. Focus: ETL, indexes, aggregation queries,
privacy by design (no personally identifying data in the analytics store).

## 3. What every project must include

| Artefact | Minimum |
|---|---|
| Requirements | 8 functional, 4 non-functional with measures |
| Domain model | OOP with invariants, 2+ patterns justified |
| UML | use case, class, one sequence, component, deployment |
| API | REST, correct status codes, problem+json, validation, auth |
| Persistence | schema with constraints, migrations described, soft delete where required |
| Tests | ≥ 25 automated, including failure and authorisation cases |
| Documentation | 4 ADRs, test plan, scalability note, README with run instructions |
| Demo | one command, reproducible, with expected output |

## 4. Submission checklist

- [ ] `README.md` explains how to run and what is not implemented
- [ ] No secrets, no real personal data
- [ ] Tests pass from a clean checkout
- [ ] Diagrams are generated from source and match the code
- [ ] ADRs state alternatives and at least one negative consequence
- [ ] The demo script has been run on a machine other than the author's
