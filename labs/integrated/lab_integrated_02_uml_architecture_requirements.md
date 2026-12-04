# Integrated Lab 2 — Requirements + UML + Architecture

**Modules:** 01, 05, 09 · **Time:** 4 hours · **Weight:** 10 marks (of the integrated set)

## Objectives

Trace one system from a stakeholder's sentence to an architecture with recorded decisions, and
keep every artefact consistent with the others.

## Scenario

A department wants to replace email-based **thesis supervision tracking**. Supervisors and
students agree milestones; the department needs to see progress and flag students at risk.

## Tasks

### Task 1 — Elicitation and requirements (2 marks)

Write:

- three stakeholder groups, each with one goal and one fear;
- 8 functional requirements (prioritised);
- 3 quality-attribute scenarios with numbers (one about **confidentiality** of supervision
  notes, one about **availability during the submission deadline**, one about **modifiability**
  of the milestone template).

### Task 2 — Use cases and traceability (2 marks)

A use-case diagram with ≥ 6 use cases, and a traceability table mapping every use case to at
least one requirement and one test scenario. Any use case with no requirement is scope creep —
remove it or justify it.

### Task 3 — Class and sequence models (2 marks)

A class diagram for the domain (`Student`, `Supervisor`, `Thesis`, `Milestone`, `Meeting`,
`Note`, `RiskFlag`) with multiplicities, one association class if the domain needs one, and a
sequence diagram for "supervisor flags a student at risk", including the authorisation check
and the notification.

### Task 4 — Architecture and ADRs (3 marks)

Propose **two** architectures (e.g. modular monolith vs a two-service split of notifications)
and compare them against your three quality attributes. Then:

1. choose one and justify it;
2. write three ADRs (structure choice, confidentiality of notes, notification mechanism);
3. draw a component and a deployment diagram for the chosen option.

### Task 5 — Consistency audit (1 mark)

List every place where an artefact could disagree with another (class name in the sequence
diagram vs class diagram; use case vs requirement; ADR vs deployment diagram). Check each one
and record what you fixed. **This audit is the point of the lab**: models that disagree are
worse than no models.

## Expected results

| Artefact | Quality bar |
|---|---|
| Requirements | 8 FRs, 3 NFR scenarios with verifiable numbers |
| Use cases | ≥ 6, all traced to requirements and test scenarios |
| Class/sequence | correct multiplicities; authorisation visible in the sequence |
| Architectures | two options compared against the NFRs, one chosen |
| ADRs | three, each with alternatives and a negative consequence |
| Audit | at least three real inconsistencies found and fixed |

## Testing instructions

There is no code, so the "test" is a consistency check:

1. Every class in a sequence diagram exists in the class diagram (exact spelling).
2. Every use case appears in the traceability table.
3. Every NFR is referenced by at least one architectural decision.
4. Every ADR names the diagram it affects.

Record the four checks and their results in `audit.md`.

## Deliverables

`requirements.md`, `model/` (`.mmd`/`.puml` sources + renders), `architecture.md`,
`docs/adr/adr-001..003.md`, `audit.md`.

## Assessment criteria

| Criterion | Marks |
|---|---|
| Requirements testable, prioritised, with stakeholder fears | 2 |
| Use cases traced; no orphan scope | 2 |
| Class/sequence correct, including authorisation | 2 |
| Two architectures compared against the NFRs; ADRs with negatives | 3 |
| Consistency audit finds and fixes real problems | 1 |

## Extension activities

1. Add a confidentiality requirement that changes the data model (e.g. notes visible only to
   the supervisor) and record which artefacts had to change.
2. Model a second sequence for "student disputes a risk flag" and see whether your class model
   supports it.
3. Estimate the build with story points per use case and compare with the other group's
   estimate; explain the difference.
