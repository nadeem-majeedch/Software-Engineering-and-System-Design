# Module 12 — Assignments

---

## Assignment 12.1 — Capacity Estimate for a Real Product (basic)

**Time:** 3 hours · **CLO7** · **Deliverable:** `a121.md` + `estimate.py`

### Scenario

A regional university wants a mobile app for 60 000 students: timetable, grades, notifications,
cafeteria menu. Assume 30 % daily active users, 12 actions per active user per day, 80 % reads.

### Tasks

1. **Assumptions (2 marks).** Tabulate every assumption with its value and source (given, estimated,
   guessed). Mark the two you are least confident about.
2. **Numbers (3 marks).** Compute average and peak QPS (state your peak factor), egress per second,
   and storage for one year. Show formulas, not just results.
3. **Model (3 marks).** Write `estimate.py` that takes the assumptions as parameters and prints the
   table. Run it for 1× and 3× your DAU estimate.
4. **Conclusion (2 marks).** State which component is the design problem at this scale (be specific:
   "not the database, the registration-week spike" style) and what you would *not* build.

### Rubric

| Criterion | Marks | Full marks |
|---|---|---|
| Assumptions | 2 | explicit, with confidence marked |
| Computation | 3 | formulas visible; peak factor justified |
| Model | 3 | parameterised; both runs shown |
| Conclusion | 2 | specific, includes what not to build |

---

## Assignment 12.2 — Scaling Plan With Costs (advanced)

**Time:** 5 hours · **CLO7** · **Deliverable:** `a122/` (plan + model + diagram)

### Scenario

An exam-results portal: 40 000 students, results released at a single moment. Traffic: 40 000
sessions in 10 minutes, each fetching a transcript (~20 KB) and a results page (~60 KB). After the
first hour, traffic drops to 100 req/s for a week.

### Tasks

1. **Estimate the spike (2 marks).** Requests/s during release, egress/s, and total data served in
   the first 10 minutes. State assumptions.
2. **Design (3 marks).** Propose an architecture with a CDN, a cache, and a database strategy.
   Explain what is cacheable and for how long, and what must not be cached (authentication,
   personal data).
3. **Bottleneck (2 marks).** Compute utilisation for five components at peak and name the first
   limit. Then name the second.
4. **Cost (2 marks).** Estimate cost for the first hour at published rates for egress and compute;
   state which line dominates and one way to cut it in half.
5. **Failure (1 mark).** What happens if the CDN misses everything at t=0, and how do you prevent
   the origin from collapsing?

### Rubric

| Criterion | Marks | Full marks |
|---|---|---|
| Spike estimate | 2 | arithmetic shown |
| Design | 3 | correct cacheability decisions incl. privacy |
| Bottleneck | 2 | computed, two limits named |
| Cost | 2 | dominant line identified, halving plan |
| Failure | 1 | origin-protection mechanism named |

### Extension

Add a second region for students abroad and state the legal constraint on where personal data may be
cached.
