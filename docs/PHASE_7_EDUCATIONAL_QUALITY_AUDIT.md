# Phase 7 — Educational Quality Audit

Scope: all 13 notebook sources (`tools/notebook_sources/SE01…SE13.py`, 15 204 lines, which are the
reviewable originals — the `.ipynb` files are generated) plus the labs, quizzes and assignments
they point at. Reading was by section rather than by heading count: the earlier phase's validator
proves 18 headings exist; this audit asks whether the words under them teach anything.

**How much was read.** SE03 and SE05 were read in full (§1–§7 and §1–§6 respectively) and are
assessed in detail below. SE01, SE04, SE06, SE07, SE08 and SE11 were read in the sections that
carry the technical claims (§4 concepts, §7–8 code, §10 common errors). SE02, SE09, SE10, SE12,
SE13 were read selectively — introductions, objectives, diagrams and the items flagged by grep
(`CAP`, `idempot`, mocking, status codes). Where I did not read a section, this report does not
claim it is correct, only that nothing in it contradicted what I did read.

## 1. Module-by-module matrix

| Module | Intro + objectives | Concepts | Code | Expected output | Exercises / questions | Verdict |
|---|---|---|---|---|---|---|
| SE01 Foundations | full, Bloom levels per LO | Brooks, ISO 25010, lifecycles, requirements, debt, ethics | estimation model | captured | present | Strong |
| SE02 OOP | **intro was empty** (fixed) | encapsulation to polymorphism, composition vs inheritance | invariants, refactor | captured | present | Good after fix |
| SE03 SOLID | full | see §2 below | 4 bad→good pairs | captured | present | Excellent |
| SE04 Patterns | **intro was empty** (fixed) | 5 patterns, each from a problem | bad→good per pattern | captured | present | Good after fix |
| SE05 UML | full | see §3 below | Mermaid sources validated | n/a | present | Very good |
| SE06 Testing | full | levels, doubles, coverage's limits | doubles demonstrated | captured | present | Strong |
| SE07 REST | full | method semantics, status codes, pagination, ETag | stdlib API | captured | present | Strong |
| SE08 FastAPI | full | validation, DI, auth, authz | app + tests | captured | present | Strong |
| SE09 Architecture | full | layering, boundaries, QA scenarios, ADRs | ADR example | captured | present | Good |
| SE10 Microservices | full | cost first, then sagas, contracts | saga demo | captured | present | Strong |
| SE11 Distributed | full | CAP stated carefully (see §4) | oversell demo | captured | present | Excellent |
| SE12 System design | full | capacity, Little's Law, caching, sharding | capacity model | computed | present | Strong |
| SE13 Capstone | full | end-to-end, partial-index defect | full walkthrough | captured | present | Strong |

## 2. SE03 — SOLID (read in full; the highest-risk module for teaching errors)

Every claim the audit brief asks about is handled correctly:

- **Five principles, correct interpretations.** SRP is defined as *a reason to change traced to a
  stakeholder*, with the counter-example that splitting `Money.add`/`Money.subtract` is wrong —
  which is the distinction most textbooks miss. OCP is Meyer's, with three mechanisms ranked by
  cost and an explicit "when OCP is wrong" paragraph and the rule of three.
- **LSP as a contract, not syntax.** §4.3 gives the precondition/postcondition/invariant/history
  table, then the `Square`/`Rectangle` failure with the correct conclusion: the fix is not a better
  `Square` but not modelling it as a `Rectangle`. The code demonstrates the silent wrong answer
  (16 instead of 20) rather than an exception — which is the pedagogically important part.
- **DIP vs DI is stated explicitly** (§4.5): "dependency injection is the *mechanism*; dependency
  inversion is the *principle*… you can inject concretions and still violate DIP." That is exactly
  the confusion the audit asked me to look for, and it is pre-empted.
- **Patterns are not sold as universally good.** §4.2 warns about premature OCP and the "abstract
  factory factory" pathology; §7.1 ends with a table whose last row is "Cost — 4 protocols + 6
  classes" and the sentence "the cost is real… for a script run once, it is not."
- **ISP** is defined by client pain (`NotImplementedError`, 15-stub doubles), with `Protocol` as the
  cheap fix. **DRY/KISS/YAGNI** are defined as knowledge-not-text, with premature abstraction named
  as DRY's failure mode.

No defects found in SE03 beyond the empty introduction (remediation item 4).

## 3. SE05 — UML (read in full)

- **Notation table** is correct for all six relationships, including that realization is a *dashed*
  line with a hollow triangle while generalization is solid — a distinction students routinely get
  wrong.
- **Multiplicity** is explained from the far end (`Student "1" -- "0..*" Enrollment` = one student
  has many enrolments), with the range forms tabulated.
- **Association class** is used correctly for `Enrollment`, with the reason (`grade` belongs to the
  pair, not to `Student`).
- **Aggregation vs composition** is framed as a *policy decision* that must be stated: the module
  composes `Course` into `Department` and then says that in a real university courses outlive
  departments, at which point aggregation is the honest notation. That is the correct teaching
  move — the notation is not the point, the policy is.
- **Diagram selection** is justified per type, including the anti-pattern "drawing internal steps as
  use cases (Validate password)".
- **One defect found and fixed** (remediation item 10): §6.4 claimed a unique constraint plus retry
  fixes the capacity race in the sequence diagram. A unique constraint prevents duplicate
  enrolments; it cannot prevent overselling. The text now separates the two fixes.
- **Notation caveat:** §6.1 draws the use-case diagram as a Mermaid `flowchart`, not real use-case
  notation. Mermaid has no use-case diagram, so this is a reasonable compromise, but the text does
  not say so — a student could believe actors are `([Student])` nodes in UML.

## 4. Distributed systems and system design

- **CAP is stated carefully and correctly** (SE11 §6.1 "CAP as a partition-time decision, and
  PACELC otherwise"), and the common-errors table lists `"CAP says pick 2"` as a *misreading* whose
  correction is to state PACELC. This is better than most course material.
- **Partial failure, idempotency, retries** are demonstrated rather than asserted: SE11 shows the
  oversold stock counter, SE10 shows a compensating saga and an idempotent replay, and both
  notebooks distinguish "the dedupe key written before the effect" from "after the effect".
- **System design** uses explicit assumptions and computed capacity (Little's Law, working set,
  fan-out), and SE12's §8 is a worked problem with numbers rather than a diagram of boxes.
- **Microservices are not sold as a default**: SE10 opens by saying most teams that adopt them
  would have been better served by a well-structured monolith, and asks for the boundary to be
  justified in writing.

## 5. Testing material

SE06 separates levels (unit, integration, contract, end-to-end), doubles (stub, fake, spy, mock —
with mock defined as "spy with expectations set up-front" for interaction testing), and treats
coverage as a metric with known limits rather than a target. The common-errors table includes
"Mock assertion always true" (`assert mock.anything` is truthy) with the fix (`spec=`,
`return_value`, assert on `call_args`) — a real trap, correctly stated.

## 6. Consistency with the syllabus

The module numbering, titles, CLO mapping and assessment instruments agree with
`syllabus/learning-outcomes.md` and `docs/COURSE_COVERAGE_MATRIX.md`; the matrix's CLO→instrument
column resolves to files that exist. The 8-hour study estimates per module remain planning figures:
nobody has taught this material, so they are unmeasured, and that is stated in KNOWN_LIMITATIONS.

## 7. Findings summary

| Severity | Count | Items |
|---|---|---|
| High | 2 | ten empty Introductions (fixed); SE04 unrunnable on Python 3.12 (fixed) |
| Medium | 1 | SE05 taught the wrong capacity fix (fixed) |
| Low | 2 | use-case diagram is a flowchart without saying so; 8-hour estimates unmeasured |

## 8. What this audit did not establish

- That the material teaches *well*. Nothing here substitutes for a cohort: clarity, pacing, and
  whether the exercises are the right difficulty are untested.
- That every code cell's printed number still matches its "Expected output" block. Outputs were
  captured from real runs during implementation and spot-checked here (SE03 §7.1/7.2/7.3 match),
  but no automated diff exists.
- Full reading of SE01, SE02, SE09, SE10, SE12 and SE13. Their structure, objectives and diagrams
  were checked; their prose was sampled.
- That the quiz answer keys are correct beyond the reasoning review done in the implementation
  phase; this audit re-read none of the 13 keys.
