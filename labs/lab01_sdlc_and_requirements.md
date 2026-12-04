# Lab 01 — From Problem Statement to Testable Requirements

**Module:** 01 · **Time:** 2 hours · **Weight:** 10 marks

## Objectives

1. Turn a vague request into a precise problem statement.
2. Write functional and non-functional requirements, with the latter as testable
   quality-attribute scenarios.
3. Select a lifecycle model and justify it against uncertainty and consequence of failure.
4. Estimate effort and identify the top three project risks.

## Background

The registrar of a mid-sized university says: *"Our enrolment system is a mess. Students
queue for hours, we sometimes over-enrol a section, and nobody trusts the reports. Can you
build us something?"*

This is a **request**, not a problem statement. It contains no scope, no measure of success,
and no statement of what must *not* change. Your job in this lab is to produce the artefacts
that make it workable.

## Required tools

- A text editor or Markdown editor. No code is required.
- The notebook `notebooks/SE01_Software_Engineering_Foundations.ipynb`, sections 4 and 12.

## Tasks

### Task 1 — Problem statement (2 marks)

Write one paragraph (≤ 120 words) that states: who is affected, what is currently wrong,
what the system must achieve, and what is explicitly out of scope. Then list **three
questions you must ask the registrar** before committing to a design.

> A good statement names a measurable pain ("students wait up to 40 minutes during
> registration week") rather than a solution ("we need a web app").

### Task 2 — Functional requirements (2 marks)

Write 6–8 functional requirements in the form `FR-n: The system shall ...`. Each must be
observable by a test. Mark each **Must / Should / Could**.

Example: `FR-3: The system shall prevent enrolment in a section whose capacity is reached.`

### Task 3 — Non-functional requirements (3 marks)

Write **four** quality-attribute scenarios using the template:

```
Source:      ...
Stimulus:    ...
Artefact:    ...
Environment: ...
Response:    ...
Measure:     ...
```

At least one must concern **performance under peak load**, one **security/privacy**, and one
**maintainability**. Each measure must be something you could actually verify (a percentile,
a time, a count, a percentage).

### Task 4 — Lifecycle model (2 marks)

Choose Waterfall, iterative/incremental, or agile (Scrum). Justify in ≤ 150 words by
referring to (a) how well requirements are understood, (b) the cost of failure, and (c) how
often the customer is available. Then state one thing your chosen model makes *harder*.

### Task 5 — Plan and risks (1 mark)

Produce a five-line plan (milestones with a week number each) and a risk table with three
risks: likelihood, impact, and one mitigation each.

## Expected results

| Artefact | Quality bar |
|---|---|
| Problem statement | names a measurable pain; states scope and non-scope |
| 6–8 FRs | each observable, unambiguous, prioritised |
| 4 NFR scenarios | every field filled; measures are verifiable numbers |
| Model choice | justified against uncertainty and cost of failure; names a downside |
| Plan/risks | milestones are demonstrable; risks have mitigations |

## Testing your requirements

Apply these five checks to each requirement and record the result:

1. **Testable** — can you write a pass/fail check?
2. **Unambiguous** — would two readers implement it the same way?
3. **Necessary** — does it trace to the problem statement?
4. **Feasible** — is it achievable within the constraints?
5. **Non-conflicting** — does it contradict another requirement?

If a requirement fails a check, rewrite it. Keep the failed version and the rewrite side by
side in your submission: the rewrite is where the marks are.

## Deliverables

`requirements.md` containing: problem statement, FR table, four NFR scenarios, model
justification, plan, risk table, and the five-check audit.

## Assessment criteria

| Criterion | Marks |
|---|---|
| Problem statement is specific and scoped | 2 |
| FRs are observable, prioritised, and traceable | 2 |
| NFR scenarios complete with verifiable measures | 3 |
| Model choice justified with a stated downside | 2 |
| Plan and risks are credible | 1 |

## Extension activities

1. Rewrite three FRs as user stories with INVEST criteria, and mark which fail "Small".
2. Estimate the project with story points, then apply the planning fallacy: what would you
   multiply by, and why?
3. Write the "definition of done" you would insist on for this project.
