# Module 13 — Assignments

The capstone is assessed separately (`assessments/capstone_rubric.md`). These two assignments are the
smaller, focused pieces that feed into it.

---

## Assignment 13.1 — Capstone Requirements and Model Package (basic)

**Time:** 4 hours · **CLO3, CLO8** · **Deliverable:** `a131/` (spec + diagrams)

### Tasks

1. **Requirements (3 marks).** For the University Management and Learning Platform, write 10
   functional requirements and 5 quality-attribute scenarios with measures. Include the audit
   requirement and one about the registration-week peak.
2. **Use cases (2 marks).** A use-case diagram with the three actors and ≥ 8 use cases; a
   traceability table to requirements.
3. **Class model (3 marks).** The domain class diagram with multiplicities, an association class
   (`Enrolment`), one realization (`Repository`), one composition. Captions explain relationships.
4. **Sequence models (2 marks).** Two sequence diagrams: enrol (with capacity and duplicate paths)
   and record grade (with authorisation and audit).

### Rubric

| Criterion | Marks | Full marks |
|---|---|---|
| Requirements | 3 | testable NFRs, audit and peak included |
| Use cases + traceability | 2 | no orphan use case |
| Class model | 3 | multiplicities and relationships correct |
| Sequences | 2 | error/authorisation paths present |

---

## Assignment 13.2 — ADR Set and Scalability Note (advanced)

**Time:** 4 hours · **CLO6, CLO7, CLO8** · **Deliverable:** `a132/adr/` + `a132_scalability.md`

### Tasks

1. **ADRs (4 marks).** Four ADRs for the capstone: (a) layered structure, (b) capacity enforced in
   the database, (c) soft delete with a partial unique index, (d) outbox for notifications. Each
   with Status, Context, Decision, Consequences (including a negative) and two alternatives.
2. **Scalability note (3 marks).** Compute utilisation for five components at the stated peak
   (2 000 concurrent students), name the first bottleneck, and give a staged plan for 1×, 10×,
   100× with the cost of each stage.
3. **Test plan summary (2 marks).** One page: what is unit, integration, contract and manual; what
   is deliberately not tested and why.
4. **Consistency check (1 mark).** Show that each ADR matches the code (cite file/line) or record a
   discrepancy you found and fixed.

### Rubric

| Criterion | Marks | Full marks |
|---|---|---|
| Four ADRs | 4 | negatives and alternatives; decision-specific |
| Scalability note | 3 | computed, staged, costed |
| Test plan | 2 | honest about gaps |
| Consistency check | 1 | citations prove ADR matches code |

### Extension

Write a one-page "operational runbook": how to deploy, roll back, and diagnose the top three alerts
for the capstone.
