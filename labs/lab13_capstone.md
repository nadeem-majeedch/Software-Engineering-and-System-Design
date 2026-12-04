# Lab 13 — Capstone Integration Workshop

**Module:** 13 · **Time:** 4 hours (plus project time) · **Weight:** 10 marks

## Objectives

1. Assemble the capstone in the five milestones defined in the notebook.
2. Demonstrate each milestone with a reproducible command.
3. Prove the security and integrity properties with tests, not claims.
4. Produce the documentation package: UML, ADRs, test plan, scalability note.

## Background

The capstone is the **University Management and Learning Platform**. This lab is the supervised
workshop in which you complete milestones M1–M3 and plan M4–M5. The notebook
(`notebooks/SE13_Capstone_Project.ipynb`) contains a working reference implementation of the
domain, persistence, API, authentication and tests; your project must go beyond it (see Task 5).

## Required tools

- Python 3.10+, `fastapi`, `pydantic`, `pyjwt`, `pytest`.
- `projects/capstone/` for the brief and checklist.

## Tasks

### Task 1 — M1: domain and tests (2 marks)

Implement (or extend) the domain: students, courses, sections, enrolments, grades, with the
rules: capacity, duplicate prevention, six-active-enrolment limit, prerequisites.

**Acceptance:** ≥ 12 domain tests pass with no database, no HTTP, in under 1 second.

### Task 2 — M2: persistence and integrity (2 marks)

Schema with `UNIQUE(student_id, section_id)`, a partial unique index for soft-deleted rows,
and a `grade_audit` table. Show:

- re-enrolment after a drop now succeeds;
- a duplicate *active* enrolment still fails;
- every grade change produces an audit row.

### Task 3 — M3: API and authorisation (2 marks)

Endpoints for enrolment, dropping, transcript, grade recording and occupancy. Show a
**matrix test**: endpoint × role → expected status, including 401 and 403 cases.

**Acceptance:** the matrix test fails if you remove an authorisation check. Prove it by
removing one temporarily.

### Task 4 — M4/M5 plan (2 marks)

Write the plan for the outbox + notification worker (M4) and the packaging/documentation (M5):
tasks, order, and how you will prove each is done. Then implement **one** of them and show the
evidence (a passing idempotency test, or a `docker compose config` that validates).

### Task 5 — Beyond the reference (2 marks)

Implement one extension the reference does not have, with tests:

- prerequisites enforcement with a clear error naming the missing prerequisite; **or**
- `ETag`/`If-None-Match` on the transcript with 304 responses; **or**
- pagination with a cursor on the roster, stable under inserts.

State what was hard about it and what you had to change in the design.

## Expected results

| Check | Expected |
|---|---|
| Domain suite | ≥ 12 tests, < 1 s, no I/O |
| Integrity | duplicate blocked; re-enrol after drop allowed; audit complete |
| Authorisation matrix | all cells asserted; removing a check fails the suite |
| M4/M5 plan | ordered, each step with a proof |
| Extension | implemented, tested, and reflected on |

## Testing instructions

```bash
pytest -q tests/domain            # fast
pytest -q                         # everything
uvicorn app.main:app --reload     # demo
```

Produce a **demo script** (`demo.sh` or `DEMO.md`) that a grader can paste: it must create
data, enrol, grade, fetch a transcript, and show the two error cases. Expected output included.

## Deliverables

Code, tests, `docs/` (UML sources, 4 ADRs, test plan, scalability note), `DEMO.md`, and a
one-page reflection: the three decisions you would change with more time and why.

## Assessment criteria

| Criterion | Marks |
|---|---|
| Domain rules isolated and tested | 2 |
| Persistence integrity including soft-delete fix | 2 |
| API + authorisation matrix | 2 |
| M4/M5 plan with proofs; one item implemented | 2 |
| Extension beyond the reference, with reflection | 2 |

## Extension activities

1. Add a second role (registrar) with reporting endpoints and extend the matrix.
2. Add an outbox and a worker, and test the crash-between-commit-and-publish case.
3. Add a load test with 100 concurrent enrolments against one section and report the observed
   behaviour (this will expose the missing queue).
