# Module 06 — Assignments

---

## Assignment 6.1 — Test Plan for a Feature (basic)

**Time:** 3 hours · **CLO4** · **Deliverable:** `a61_test_plan.md` + `tests/`

### Scenario

A feature lets a student apply for an extension on an assignment: the request has a reason, an
attachment (optional), and a requested date. Staff approve or reject.

### Tasks

1. **Scope (1 mark).** What is in scope, what is out of scope, and what you will not test (with a
   reason). "Everything" is not an answer.
2. **Techniques (3 marks).** Apply equivalence partitioning and boundary-value analysis to the
   requested date (must be after today and within 14 days) and to the reason length (10–500 chars).
   Tabulate the classes and the values you will use.
3. **Cases (3 marks).** Write 12 test cases in a table: id, preconditions, steps, expected result,
   level (unit/integration/HTTP). Include at least three authorisation cases and one attachment
   edge case (too large, wrong type).
4. **Implementation (2 marks).** Implement at least six of them with pytest.
5. **Traceability (1 mark).** Map each requirement to at least one test case.

### Rubric

| Criterion | Marks | Full marks |
|---|---|---|
| Scope with exclusions | 1 | exclusions justified |
| Partition/boundary table | 3 | boundaries computed, not guessed |
| 12 cases | 3 | expected results are observable; auth cases present |
| Implementation | 2 | tests fail for the right reason |
| Traceability | 1 | complete matrix |

---

## Assignment 6.2 — Mutation Testing Report (advanced)

**Time:** 4 hours · **CLO4** · **Deliverable:** `a62_report.md` + tests

### Tasks

1. **Baseline (1 mark).** Take a module with existing tests. Record line and branch coverage and the
   number of tests.
2. **Mutants (3 marks).** Introduce ten mutants by hand (comparison flips, off-by-one, removed
   validation, changed constant, swapped branch). For each: the diff, whether existing tests detect
   it, and the failure message.
3. **Strengthen (3 marks).** Add tests that kill the survivors. For each new test, state which
   behaviour it protects and why the original suite missed it.
4. **Analysis (2 marks).** What class of defects did the suite miss, and what does that suggest about
   coverage as a metric? Give one policy you would adopt for your team.
5. **Limits (1 mark).** Name two mutants that are *equivalent* (no observable behaviour change) and
   explain why chasing them is waste.

### Rubric

| Criterion | Marks | Full marks |
|---|---|---|
| Baseline measured | 1 | real numbers |
| Ten mutants documented | 3 | diffs and detection results |
| Survivors killed | 3 | each test justified |
| Analysis | 2 | insight about coverage, actionable policy |
| Equivalent mutants | 1 | correctly identified |

### Extension

Automate the mutation loop with a small script (edit → run tests → record) and report the time cost.
