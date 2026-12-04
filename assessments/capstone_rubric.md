# Capstone Assessment Rubric

**Project:** University Management and Learning Platform · **Weight:** 20 % of the course
**Format:** teams of 1–3 · **Assessment:** artefact review + 10-minute demonstration + 5 minutes of questions

A mark below 40/100 is a fail for CLO8 and therefore for the course, regardless of other marks.

## Criteria (100 marks)

| # | Criterion | Marks | Excellent (full marks) | Adequate (half) | Insufficient (zero–low) |
|---|---|---|---|---|---|
| 1 | Requirements and NFRs | 10 | 10+ testable FRs; 5 NFR scenarios with measures and loads; priorities; traceability to code | requirements present but some untestable | wishes, no measures |
| 2 | Domain design (OOP, SOLID) | 15 | rules in domain objects; invariants enforced; no framework leakage; abstractions justified | rules mostly in services; some leakage | logic scattered in handlers |
| 3 | Patterns and their justification | 10 | ≥ 2 patterns with a named variation point and a stated cost; one rejected pattern explained | patterns used, weakly justified | patterns named only |
| 4 | Persistence and integrity | 15 | constraints enforce rules; transactions correct; soft delete + audit; concurrency-safe | constraints present, some gaps | application-level checks only |
| 5 | API design | 15 | correct methods/status codes; problem+json; bounded pagination; no mass assignment; versioning considered | mostly correct; some 200-with-false | ad-hoc, wrong codes |
| 6 | Authentication and authorisation | 10 | token-derived identity; per-object authorisation; matrix tests; secrets from environment | auth works, authorisation partial | role from body; hardcoded secret |
| 7 | Automated tests | 15 | ≥ 25 meaningful tests incl. failure paths; coverage reported with gaps named; fast domain suite | ≥ 15 tests, happy paths dominate | few or assertion-free |
| 8 | Documentation (UML + ADRs) | 10 | 5 diagram types from source; 4 ADRs with alternatives and negatives; consistent with code | some diagrams, ADRs thin | diagrams missing or inconsistent |
| 9 | Scalability and operations | 5 | first bottleneck computed with assumptions; staged plan; health checks and logs | qualitative analysis | none |
| 10 | Demonstration and reflection | 5 | reproducible demo script; answers questions about any part; honest limitations and next steps | demo works, answers partial | cannot demo |

## Demonstration checklist (assessed in criteria 9–10)

The team must, in 10 minutes:

- [ ] Start the system with one documented command
- [ ] Register a student and log in
- [ ] Enrol the student, showing a 201 with `Location`
- [ ] Attempt a duplicate enrolment, showing 409 and the problem+json body
- [ ] Attempt a grade write as a student, showing 403
- [ ] Record a grade as faculty and show the audit row
- [ ] Fetch the transcript and show the computed GPA
- [ ] Show the test suite running (and its runtime)
- [ ] Show one diagram and one ADR that matches the code
- [ ] State the first bottleneck at their stated peak load

## Automatic deductions

| Issue | Deduction |
|---|---|
| Secret, token or password committed | −10 and the submission is returned |
| Real personal or institutional data | −10 |
| Claiming untested behaviour works | −5 per claim |
| Tests that assert nothing | −2 each |
| No demo script | −5 |
| Code that cannot run from a clean checkout | −15 until fixed |

## Team assessment

- The rubric mark applies to the team, adjusted individually only when the reflections and
  repository history disagree.
- Each member must be able to explain any part of the code; inability to explain a component
  reduces that member's mark by up to 20 %.
- A member who did not contribute (per reflection and history) receives an individual mark based on
  their contribution.

## Feedback template

```
Criterion score:  __/100
Strengths (two specific):
  1.
  2.
Priority improvements (two, ordered):
  1.
  2.
Evidence checked: tests run / demo observed / files reviewed
Not verified (if any):
```

Instructors must complete the "not verified" line honestly: a rubric that implies everything was
checked is not credible.
