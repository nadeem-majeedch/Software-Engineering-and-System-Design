# Module 10 — Assignments

---

## Assignment 10.1 — Decomposition and the Case Against (basic)

**Time:** 3 hours · **CLO6** · **Deliverable:** `a101.md`

### Tasks

1. **Decompose (3 marks).** For a campus marketplace (listings, offers, payments, messaging), propose
   four services: name, capability, data owned, and one thing it must never read directly.
2. **Boundaries (2 marks).** For each boundary, name a change that should affect only one service.
   If you cannot, the boundary is wrong — revise it.
3. **The case against (3 marks).** Write 300 words arguing that this marketplace should be a modular
   monolith for the first year. Include two concrete costs you avoid and one capability you give up.
4. **Decision rule (2 marks).** Write the trigger that would make you split ("we will split when
   …"), with a measurable condition.

### Rubric

| Criterion | Marks | Full marks |
|---|---|---|
| Decomposition | 3 | data ownership explicit; capability-based |
| Boundary test | 2 | change scenarios are real |
| Case against | 3 | concrete costs and a real trade |
| Trigger | 2 | measurable, not vague |

---

## Assignment 10.2 — Saga Design and Failure Analysis (advanced)

**Time:** 5 hours · **CLO6, CLO7** · **Deliverable:** `a102/` + `a102_analysis.md`

### Scenario

A conference registration: reserve seat → apply discount code → charge card → issue ticket →
send confirmation. Each step may fail; the discount service is owned by another team and is
occasionally unavailable.

### Tasks

1. **Saga model (3 marks).** Draw the saga with steps, compensations, and the state machine. For
   each step, state whether the compensation is perfect or imperfect (e.g. an email cannot be
   unsent) and how you order steps because of that.
2. **Implement (3 marks).** A working in-process implementation with idempotent steps, a scriptable
   fake for each dependency, and tests for: card declined, discount service down, confirmation send
   failure.
3. **Failure analysis (2 marks).** For each of the three failures: user-visible state, the
   compensation run, and what an operator must do if a compensation itself fails.
4. **Observability (2 marks).** Emit one event per saga transition with a correlation id, and show a
   log of one successful and one compensated flow.

### Rubric

| Criterion | Marks | Full marks |
|---|---|---|
| Saga model | 3 | imperfect compensations identified and ordered last |
| Implementation | 3 | idempotent; all three failure tests present |
| Failure analysis | 2 | operator action for failed compensations |
| Observability | 2 | correlated transition log |

### Extension

Add a timeout on the discount call and show the saga proceeding without the discount rather than
failing the whole registration; discuss whether that is the right product decision.
