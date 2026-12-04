# Module 05 — Assignments

---

## Assignment 5.1 — Model an Existing System (basic)

**Time:** 3 hours · **CLO3** · **Deliverable:** `a51/` (sources + renders) + `a51_notes.md`

### Tasks

1. **Choose (1 mark).** Pick a system you use (library catalogue, gym booking, campus portal). Write
   its scope in two sentences and name three actors.
2. **Use case + class (3 marks).** Produce a use-case diagram (≥ 6 use cases, one include, one
   extend) and a class diagram (≥ 7 classes, multiplicities on every association, one
   generalization, one composition).
3. **Sequence + state (3 marks).** One sequence diagram for the most important scenario including an
   error path, and one state machine for the object with the richest lifecycle.
4. **Verify (2 marks).** Produce an object diagram instantiating the class model for one scenario.
   Record one modelling error it revealed and how you fixed it.
5. **Reflect (1 mark).** Which diagram would you show a new developer first, and why?

### Rubric

| Criterion | Marks | Full marks |
|---|---|---|
| Scope and actors | 1 | clear boundary |
| Use case + class | 3 | multiplicities correct; relationships justified |
| Sequence + state | 3 | error path present; guards/events correct |
| Object diagram verification | 2 | a real inconsistency found and fixed |
| Reflection | 1 | audience-based reasoning |

---

## Assignment 5.2 — Diagrams From Code, Code From Diagrams (advanced)

**Time:** 4 hours · **CLO2, CLO3** · **Deliverable:** `a52/` + `a52_report.md`

### Tasks

1. **Reverse-engineer (3 marks).** Take a 300+ line module (yours or `examples/`) and produce a
   class diagram from the code. Every class, public method and association must appear; note where
   the code has *no* clear structure.
2. **Critique (2 marks).** Identify three places where the diagram exposes a design problem (cycle,
   god class, hidden dependency). Explain the problem in terms of coupling/cohesion.
3. **Redesign (3 marks).** Draw the improved class diagram, then implement the change in code.
   Keep behaviour identical and prove it with tests.
4. **Round-trip check (2 marks).** Regenerate the diagram from the new code and compare with your
   intended design. Record every difference and decide which is right.

### Rubric

| Criterion | Marks | Full marks |
|---|---|---|
| Faithful reverse-engineered diagram | 3 | matches code, including awkward parts |
| Critique | 2 | problems are structural, not cosmetic |
| Redesign + implementation | 3 | behaviour preserved, proven by tests |
| Round-trip check | 2 | differences found and adjudicated |

### Extension

Write a one-page guide for your team on keeping diagrams and code in sync (tooling, review rule,
what to do when they diverge).
