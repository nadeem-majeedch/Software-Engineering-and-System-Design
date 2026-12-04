# Module 01 — Assignments

Two assignments: one **basic**, one **intermediate**. Each is worth 10 marks.

---

## Assignment 1.1 — Requirements and Lifecycle for a Campus Lost-and-Found (basic)

**Time:** 2–3 hours · **CLO1** · **Deliverable:** `a11_lost_and_found.md`

### Scenario

The student affairs office tracks lost items in a spreadsheet. Students email descriptions;
staff search manually; nothing is ever claimed on time.

### Tasks

1. **Stakeholders (2 marks).** Identify four stakeholder groups, each with one goal and one fear.
2. **Functional requirements (3 marks).** Write 8 requirements as `FR-n`, prioritised MoSCoW. At
   least two must concern the *claim* process (proof of ownership).
3. **NFRs (3 marks).** Write three quality-attribute scenarios with measures: one about
   **availability during exam weeks**, one about **confidentiality of item photos**, one about
   **modifiability of the category list**.
4. **Lifecycle (2 marks).** Choose a model and justify it in ≤ 120 words against uncertainty and
   cost of failure. Name one thing your choice makes harder.

### Rubric

| Criterion | Marks | Full marks |
|---|---|---|
| Stakeholders with goals and fears | 2 | fears are specific ("a student's photo becomes public") |
| 8 FRs | 3 | observable, unambiguous, prioritised, traceable to a stakeholder |
| 3 NFR scenarios | 3 | every field filled; measures verifiable; load stated |
| Lifecycle justification | 2 | references uncertainty and consequence; names a downside |

### Extension

Add a misuse case ("someone claims an item that is not theirs") and the requirement it implies.

---

## Assignment 1.2 — Technical Debt and Maintenance Plan (intermediate)

**Time:** 4–5 hours · **CLO1, CLO2** · **Deliverable:** `a12_debt_plan.md`

### Scenario

You inherit a 12 000-line Python system for room booking. It has no tests, three date formats,
SQL built by string concatenation, and one 900-line module. It works, and it is the only system
the department has.

### Tasks

1. **Inventory (2 marks).** List six concrete debt items, each with: location, symptom, risk,
   and the cost of leaving it for a year.
2. **Prioritise (2 marks).** Rank them by (risk × frequency)/effort and justify the top two. Use a
   table; show the arithmetic or the reasoning.
3. **Plan (3 marks).** Write a 6-week plan that reduces the top two items **without a rewrite**.
   Each week: activity, measurable outcome, and how you will know it worked. Include how you will
   protect behaviour (characterisation tests, strangler pattern).
4. **Communication (3 marks).** Write a one-page memo to a non-technical manager explaining why
   the work is needed, what it will *not* deliver (no new features), and what happens if it is not
   done. No jargon without a definition.

### Rubric

| Criterion | Marks | Full marks |
|---|---|---|
| Debt inventory | 2 | specific, with location and cost, not generic |
| Prioritisation | 2 | reasoning shown; top two defensible |
| Plan | 3 | incremental, measurable, protects behaviour |
| Memo | 3 | honest about what it does not deliver; jargon explained |

### Extension

Estimate the plan in story points, then apply the planning fallacy: state your multiplier and why.

---

## Marking notes (instructor)

- Award no marks for a requirement that cannot be tested; ask the student to rewrite rather than
  guess the intent.
- In 1.2, a plan that starts with "rewrite the system" is capped at 4/10: the scenario explicitly
  forbids it.
- Plans that do not mention how existing behaviour is protected lose the second half of Task 3.
