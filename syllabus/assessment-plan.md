# Assessment Plan

## Weighting

| Component | Weight | Individual/group | CLOs |
|---|---|---|---|
| Quizzes (13, best 12) | 10 % | individual | CLO1–CLO7 |
| Module labs (13) | 20 % | individual | CLO1–CLO7 |
| Assignments (best 10 of 13 × 2) | 20 % | individual | CLO1–CLO7 |
| Integrated labs (5) | 10 % | pairs permitted | CLO2–CLO7 |
| Final examination | 20 % | individual | CLO1–CLO7 |
| Capstone project and defence | 20 % | teams of 1–3 | CLO2–CLO8 |

The capstone is worth 20 % but is **gate-kept**: a mark below 40 % on the capstone is a
fail for CLO8 and therefore for the course (see `learning-outcomes.md`).

## Component detail

### Quizzes (10 %)

- 13 sets, one per module: ≥ 10 multiple-choice and ≥ 5 scenario questions each.
- Released after the module's lab; open-book, 20 minutes, online.
- Best 12 of 13 count, so one missed quiz for illness needs no paperwork.
- Keys and reasoning: `quizzes/answers/` (instructor-only).

**Why MCQs at all.** They are cheap to mark and effective for *misconceptions* — the
distractor sets are built from the errors students actually make (CAP misstatement,
Strategy/State confusion, 401 vs 403, idempotency of PUT vs POST).

### Module labs (20 %)

Each lab is marked out of 10 against the criteria printed in the lab file:

| Criterion | Marks |
|---|---|
| Tasks completed and correct | 4 |
| Tests or verification evidence supplied | 2 |
| Explanation of design decisions | 2 |
| Code quality (naming, structure, no dead code) | 1 |
| Extension activity attempted | 1 |

Full marks require the **verification evidence**: a captured test run, a status-code
matrix, or a measured comparison. "It works" without evidence earns 0 of the 2 verification
marks.

### Assignments (20 %)

Two per module, graded basic / intermediate / advanced. Each has a rubric in
`assignments/`. Best 10 of 13 modules count (20 assignments attempted, 10 counted), which
allows students to prioritise depth over coverage without penalty.

**Late policy:** 10 % per day up to three days; zero after that unless an extension was
agreed in advance.

### Integrated labs (10 %)

Five cross-module labs (`labs/integrated/`). Pairs are permitted because the work is
larger; each partner submits an individual reflection identifying their contribution, and
the mark is adjusted if the reflections disagree with the repository history.

### Final examination (20 %)

- 2 hours, closed book, one A4 handwritten reference sheet.
- Section A: 10 MCQs (10 marks). Section B: 5 short answers (20 marks). Section C: 2
  design problems (20 marks) — one architecture comparison, one capacity/scaling design.
- Sample paper and marking guide: `assessments/final_exam.md`.

### Capstone (20 %)

Assessed by rubric (`assessments/capstone_rubric.md`) across nine criteria, plus a
10-minute demonstration and 5 minutes of questions. Both team members are asked
individually about any part of the code.

## Marking standards

| Band | Descriptor |
|---|---|
| 85–100 | Correct, justified, tested; limitations stated; would survive a professional review |
| 70–84 | Correct and mostly justified; minor gaps in tests or documentation |
| 60–69 | Works; justification shallow; tests cover main paths |
| 50–59 | Partially works; significant design or testing gaps; meets minimum criteria |
| 40–49 | Incomplete; some understanding shown |
| 0–39 | Does not demonstrate the outcome |

## Moderation and feedback

- Every rubric-based component is marked against the published rubric; deviations are
  written down.
- Feedback is returned within 10 working days, addressing the rubric criteria explicitly.
- A sample of capstones is second-marked.
- Marks are provisional until the examination board.

## Academic integrity

| Violation | Consequence |
|---|---|
| Copied code without attribution | Zero for the component; resubmission permitted at capped mark (first offence) |
| Fabricated test output | Zero for the component; integrity case |
| Secret or real personal data committed | Component returned unmarked; must be fixed and resubmitted |
| Team member not contributing | Individual mark reduced per the reflection and commit history |
