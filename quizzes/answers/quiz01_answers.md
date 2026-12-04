# Quiz 01 — Answer Key (instructor only)

## Part A

| Q | Answer | Why (and the misconception being tested) |
|---|---|---|
| 1 | **b** | A product includes everything needed to use and maintain it. "Larger" and "compiled" are common but wrong proxies. |
| 2 | **c** | It states a quality with a measure. (a), (b) and (d) are behaviours. |
| 3 | **b** | The V pairs each phase with a test level (requirements↔acceptance, design↔integration). It is still sequential. |
| 4 | **b** | The Product Owner owns value and ordering. Confusing this with the Scrum Master is the most common error. |
| 5 | **b** | The retrospective is the feedback mechanism; removing it removes learning, so the delay recurs. |
| 6 | **b** | Debt is future cost, which may be deliberate. "No comments" is not debt by definition. |
| 7 | **b** | Verification = built right (against spec). The others involve the real need or real users. |
| 8 | **b** | Technical, economic and operational viability. |
| 9 | **b** | Communication overhead grows faster than capacity. |
| 10 | **b** | Uncertainty plus cheap feedback is the economic argument; "more modern" is fashion. |

## Part B — Model answers

**B1.** Example:

- *Performance:* "Source: 2 000 students during registration week; Stimulus: simultaneous
  enrolment requests; Artifact: enrolment API; Environment: normal operation, peak load;
  Response: request accepted and persisted; Measure: p95 ≤ 400 ms, error rate < 0.1 %."
- *Reliability:* "Measure: ≥ 99.9 % of requests succeed over a term, with no data loss on
  restart."

Missing from the original: a **source/load**, a **measure**, and a **percentile**. "Fast" without
a load is meaningless; "reliable" without a failure definition cannot be tested. Award full
marks for any two scenarios that name a load, a percentile or rate, and a consequence.

**B2.** Options: (1) cut scope to protect the date — ship the agreed feature set, log the new
feature for v2, communicate the trade; (2) move the date — deliver the feature, accept the
reputational and contractual cost, and re-plan testing. Full marks require naming the third
variable (quality) and stating that cutting *testing* to keep both date and scope is the option
that fails in public. A student who says "do both by working harder" earns 1 of 3 at most.

**B3.** Reasonable: (a) a genuinely exploratory product with a cheap, reversible prototype and
an available customer; (b) an internal tool where failure is cheap and the user is in the room.
Dangerous: (a) a system with regulatory or financial consequences (grades, fees) where rework is
expensive and auditable requirements are mandatory; (b) a fixed-price contract with an absent
customer, where "discovery" becomes unbounded scope. Look for the reasoning, not the labels.

**B4.** It is debt because each future change costs more than it should. Costs: (1) any change
risks silent breakage (no tests) so engineers slow down or add their own checks; (2) onboarding
time and defect triage increase because behaviour is undocumented; (3) date ambiguity causes
real data errors. Action without a rewrite: add characterisation tests around current behaviour,
write a one-page module README with the date rule, and introduce one conversion helper at the
boundary (strangler-style), then migrate call sites incrementally.

**B5.** Two estimates: a **commitment** (what you will be held to) and an **expected/range**
(what you actually believe, e.g. 6–10 weeks). They differ because a commitment is a promise under
uncertainty and a range expresses uncertainty honestly. In the first two weeks: build the
riskiest slice end to end (a walking skeleton), measure it, and use reference-class data from
similar past work to recalibrate. Full marks for mentioning the cone of uncertainty or
reference-class forecasting.
