# Module 03 — Assignments

---

## Assignment 3.1 — SOLID Audit of a Real Module (basic)

**Time:** 3 hours · **CLO2** · **Deliverable:** `a31_audit.md` + refactored code

### Tasks

1. **Select (1 mark).** Choose a module of 150–400 lines that you (or your team) wrote — not from
   the course notebooks. State its purpose in one sentence.
2. **Audit (4 marks).** For each of the five principles: is it violated? Cite the exact lines and
   the actor/reason. A principle may be legitimately *not applicable* — say so with reasoning.
3. **Refactor two (3 marks).** Refactor the two most valuable violations only. Show the diff
   summary and the tests that protect the change.
4. **Judge (2 marks).** For each refactoring, state what got better, what got worse, and whether
   you would do it again.

### Rubric

| Criterion | Marks | Full marks |
|---|---|---|
| Module choice and purpose | 1 | real code, clear purpose |
| Audit per principle with citations | 4 | specific lines; "not applicable" justified |
| Two refactorings | 3 | smaller, behaviour-preserving, tested |
| Judgement | 2 | honest costs, not a sales pitch |

---

## Assignment 3.2 — Clean-Code Review of a Peer's Submission (advanced)

**Time:** 4 hours · **CLO2** · **Deliverable:** `a32_review.md`

### Scenario

You are the reviewer on a pull request that adds a 400-line feature. Your review will be judged on
whether it improves the code **and** the author's understanding.

### Tasks

1. **Summary (1 mark).** Describe what the change does in ≤ 80 words, as you understand it. If you
   cannot, that is itself a review finding.
2. **Findings (4 marks).** Ten findings, each with: file/line, severity (blocker/major/minor),
   the problem in one sentence, and a concrete suggestion. At least two must be about **naming**,
   two about **duplication or abstraction**, two about **error handling**, and one must be
   something the author did *well*.
3. **Prioritise (2 marks).** Which three would you insist on before merge, and why those three?
4. **Tone (3 marks).** Rewrite your three most critical findings so they critique the code and
   invite a response. Explain what you changed and why the original wording was worse.

### Rubric

| Criterion | Marks | Full marks |
|---|---|---|
| Accurate summary | 1 | proves comprehension |
| Ten specific findings | 4 | actionable, with suggestions, includes a positive |
| Prioritisation | 2 | risk-based reasoning |
| Tone rewrite | 3 | specific, respectful, explains the improvement |

### Extension

Add a "questions for the author" section with three questions that would change your review
depending on the answers.

---

## Marking notes

- In 3.1, an audit that finds violations everywhere with no cost analysis is capped at 5/10.
- In 3.2, findings without a suggestion earn half marks each; findings that are style preferences
  without justification earn none.
