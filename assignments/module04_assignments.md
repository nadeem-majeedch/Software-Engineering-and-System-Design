# Module 04 — Assignments

---

## Assignment 4.1 — Pattern Catalogue for a Real Codebase (basic)

**Time:** 3 hours · **CLO2** · **Deliverable:** `a41_catalogue.md`

### Tasks

1. **Find (3 marks).** In your own code (or the course's `examples/`), identify **five** uses of a
   pattern — including implicit ones (e.g. a function passed as a parameter is a Strategy). For
   each: the pattern, the file, the variation point it handles, and the alternative without it.
2. **Judge (4 marks).** For each, decide whether the pattern is justified. If not, show the simpler
   code. At least one must be judged *unjustified* (or state honestly that all five are justified
   and explain why that is unusual).
3. **Vocabulary (2 marks).** Rewrite one 20-line block of your code so a reader who knows patterns
   can recognise the structure, without adding classes if a function suffices. Explain the trade.
4. **Anti-pattern (1 mark).** Name one anti-pattern present in the code and its consequence.

### Rubric

| Criterion | Marks | Full marks |
|---|---|---|
| Five identified patterns | 3 | includes at least one implicit; correct names |
| Justification | 4 | variation point named; simpler alternative considered |
| Rewrite | 2 | clearer without ceremony |
| Anti-pattern | 1 | specific, with consequence |

---

## Assignment 4.2 — Extend a System Without Editing It (advanced)

**Time:** 4–5 hours · **CLO2** · **Deliverable:** `a42/` + `a42_report.md`

### Scenario

`examples/design_patterns/pipeline.py` (or your Lab 04 code) validates and transforms records
through a chain of steps. It must support new steps **without editing existing code**.

### Tasks

1. **Design (2 marks).** Choose the creational mechanism for step construction (registry, factory,
   entry points) and justify it in ≤ 100 words.
2. **Implement (3 marks).** Add two new steps: one that rejects records with a missing field, one
   that normalises an email address. Neither may require editing the pipeline or existing steps.
3. **Order and failure (2 marks).** Specify and implement what happens when a step raises. Is the
   record dropped, marked, or does the pipeline stop? Justify with a data-integrity argument.
4. **Tests (2 marks).** ≥ 8 tests including step order, a raising step, an empty pipeline, and the
   proof that adding a step required no edit to existing files (state the files changed).
5. **Cost (1 mark).** What did the extension mechanism cost? Where would it hurt?

### Rubric

| Criterion | Marks | Full marks |
|---|---|---|
| Creational design | 2 | justified against a simpler alternative |
| Two new steps, no edits | 3 | genuinely additive; files-changed list proves it |
| Failure semantics | 2 | explicit, justified, tested |
| Tests | 2 | order and failure covered |
| Cost | 1 | specific |

### Extension

Add a plugin loaded from an installed package and describe the deployment implications.
