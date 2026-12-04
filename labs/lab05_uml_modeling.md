# Lab 05 — Modelling a University System in UML

**Module:** 05 · **Time:** 3 hours · **Weight:** 10 marks

## Objectives

1. Produce the seven UML diagram types that carry their weight, from source text.
2. Use multiplicity, aggregation/composition and realization correctly.
3. Keep a model consistent with code and with the requirements.
4. Explain what a diagram communicates that prose cannot.

## Background

Model the **enrolment and grading** part of a university system. The rules are those of
Lab 01/02: sections have capacity, students may hold at most six active enrolments, grades
are recorded by faculty and are auditable, and students may drop before a deadline.

## Required tools

- PlantUML (local jar or the official server) or a Mermaid-capable editor.
- Notebook `SE05_UML_and_Software_Modeling.ipynb`.
- Optional: `diagrams/plantuml/` for the course's own sources as style examples.

## Tasks

### Task 1 — Use case diagram (1 mark)

Actors: Student, Faculty, Registrar. At least six use cases. Use `«include»` for mandatory
sub-behaviour (capacity check) and `«extend»` for optional behaviour (notification). State
the system boundary explicitly.

### Task 2 — Class diagram (2 marks)

Include `Student`, `Course`, `Section`, `Enrolment`, `Grade`, `Term`. Show:

- multiplicities on every association;
- `Enrolment` as an association class carrying the grade;
- one generalization (e.g. `Person → Student, Faculty`) and one realization
  (`EnrolmentRepository` implementing a `Repository` interface);
- one composition and one aggregation, each justified in a caption.

**The marks are in the multiplicities and the captions**, not in the number of boxes.

### Task 3 — Object diagram (1 mark)

Instantiate the class diagram for one concrete situation: student `s1` enrolled in two
sections, one graded. This is the diagram that catches modelling errors — if you cannot
instantiate it, the class model is wrong.

### Task 4 — Sequence diagram (2 marks)

Model `POST /enrolments` including: authentication, capacity check, duplicate check, commit,
and the 409 path. Use `alt` for the conflict. One diagram for one scenario.

### Task 5 — Activity and state machine (2 marks)

1. Activity diagram for "record grade" including the authorization decision and the audit
   write.
2. State machine for `Enrolment`: `pending → active → dropped | completed`, with the events
   that cause each transition and one guard.

### Task 6 — Component and deployment (2 marks)

Component diagram for the layered system (API, services, repositories, database) with the
dependency direction shown. Deployment diagram with nodes, artefacts, protocols and ports.
Then write ≤ 120 words: which of your seven diagrams would you keep if you could only keep
two, and why?

## Expected results

| Diagram | Must contain |
|---|---|
| Use case | 3 actors, ≥ 6 use cases, include/extend, boundary |
| Class | multiplicities on all associations, association class, 1 generalization, 1 realization, 1 composition, 1 aggregation, captions |
| Object | a valid instantiation of the class model |
| Sequence | auth, checks, commit, 409 alternative |
| Activity | authorization branch and audit write |
| State | 4 states, events, at least one guard |
| Component/deployment | dependency direction; protocols and ports on links |

## Testing instructions

1. **Render every diagram.** A diagram that does not render earns no marks.
2. **Consistency check:** every class name in the sequence/object diagrams must exist in the
   class diagram with the same spelling.
3. **Instantiation check:** create one object diagram per non-trivial association; if an
   object cannot exist under your multiplicities, fix the model.
4. **Traceability:** each use case maps to at least one requirement from Lab 01.

## Deliverables

- `model/` with `.puml` or `.mmd` sources for all seven diagrams (plus rendered SVG/PNG).
- `model/README.md` with captions explaining each diagram's purpose and assumptions.
- `consistency.md`: the traceability table (use case → requirement) and any inconsistency
  you found and fixed.

## Assessment criteria

| Criterion | Marks |
|---|---|
| Use case scope and relationships correct | 1 |
| Class diagram: multiplicities, association class, relationships justified | 2 |
| Object diagram is a valid instantiation | 1 |
| Sequence diagram models one scenario completely | 2 |
| Activity + state diagrams correct (guards, events) | 2 |
| Component/deployment correct with protocols/ports; reflection is specific | 2 |

## Extension activities

1. Model dropping a course as a sequence diagram with a policy check (deadline passed →
   409). Does your state machine need a new transition?
2. Add a package diagram and draw the dependency rule; find one cycle and remove it.
3. Generate skeletons from the class diagram by hand and compare with your Lab 02/13 code —
   where did the model and the code diverge, and which was right?
