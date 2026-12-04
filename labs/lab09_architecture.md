# Lab 09 — Comparing Architectures for One System

**Module:** 09 · **Time:** 3 hours · **Weight:** 10 marks

## Objectives

1. Derive architecture from quality attributes rather than from fashion.
2. Implement the same feature in two styles and compare them on evidence.
3. Write ADRs that record context, decision, consequences and alternatives.
4. Identify and enforce a dependency rule mechanically.

## Background

Take the enrolment service from Lab 08. Two candidate structures:

- **A — Layered:** routers → services → repositories, one package per layer.
- **B — Hexagonal:** domain at the centre, ports owned by the domain, adapters outside
  (HTTP adapter, SQL adapter), wired in a composition root.

Both must support the same use case: *enrol a student in a section, rejecting duplicates and
full sections*.

## Required tools

- Python 3.10+, `pytest`.
- Notebook `notebooks/SE09_Software_Architecture.ipynb`.

## Tasks

### Task 1 — Quality attributes first (2 marks)

Write the top four quality attributes for this system with numbers (e.g. test suite runtime,
time to add a new storage backend, p95 latency, deploy independence). Then state which
attribute each candidate architecture serves best, and which it serves worst.

### Task 2 — Implement B (3 marks)

Implement the enrolment use case in hexagonal style:

- `domain/` with entities, rules and `EnrolmentRepository` as a `Protocol`;
- `adapters/sql.py` implementing the port;
- `adapters/http.py` (FastAPI) calling a service;
- `main.py` as the only place that constructs concrete adapters.

**Acceptance:** `grep -r "sqlalchemy\|fastapi" domain/` is empty; the domain test suite runs
in under 0.2 s with no I/O.

### Task 3 — Dependency rule check (2 marks)

Write a test or script that fails if `domain/` imports any framework or adapter module. Run it
and show it failing on a deliberately introduced violation, then passing after removal.

### Task 4 — ADRs (2 marks)

Write three ADRs:

1. the choice between A and B for this system;
2. SQLite now / PostgreSQL later;
3. how capacity is enforced (database constraint vs application check).

Each with Status, Context, Decision, Consequences, Alternatives — and at least one
**negative** consequence.

### Task 5 — Comparison memo (1 mark)

One page: which architecture would you ship for a 3-person team with a 6-week deadline, and
which for a 20-person team with a 3-year horizon? Both answers need a reason and a cost.

## Expected results

| Check | Expected |
|---|---|
| Domain isolation | no framework imports inside `domain/` |
| Domain tests | < 0.2 s, no I/O |
| Dependency check | fails on a deliberate violation |
| ADRs | three, each with alternatives and a negative consequence |
| Memo | two defensible, different answers |

## Testing instructions

```bash
pytest -q tests/domain -q          # must be fast
pytest -q tests/test_dependency_rule.py
python -X importtime -c "import app.domain" # optional: show no heavy imports
```

Measure the claim: time the domain suite before and after adding an HTTP test, and report
both numbers. "Testable" is a measurement, not an adjective.

## Deliverables

`src/` with both structures (A can be the Lab 08 code), `tests/`, `docs/adr/adr-001..003.md`,
and `comparison.md`.

## Assessment criteria

| Criterion | Marks |
|---|---|
| Quality attributes with numbers before design | 2 |
| Hexagonal implementation correct and complete | 3 |
| Dependency rule enforced automatically | 2 |
| ADRs complete, with alternatives and negatives | 2 |
| Memo is specific and takes a position | 1 |

## Extension activities

1. Add a second adapter (in-memory) and show the same domain tests pass against both.
2. Add an event port and a second implementation that writes to a file; note what the
   composition root had to change.
3. Argue when the layered structure (A) is genuinely better. Give a concrete example.
