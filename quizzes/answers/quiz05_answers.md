# Quiz 05 — Answer Key (instructor only)

## Part A

| Q | Answer | Why |
|---|---|---|
| 1 | **b** | Use case diagram: actors, goals, boundary. |
| 2 | **b** | `0..*` on the Enrolment end. |
| 3 | **b** | Filled diamond = composition (ownership of lifetime). |
| 4 | **b** | `include` is mandatory; `extend` is conditional. |
| 5 | **b** | Dashed line + hollow triangle = realization (implements an interface). |
| 6 | **b** | Sequence diagram with `alt`. |
| 7 | **b** | State machines model one object's lifecycle. |
| 8 | **b** | Package cycles are a dependency problem; the dependency rule is one-way. |
| 9 | **b** | Nodes, artefacts, protocols/ports. |
| 10 | **a** | Object diagrams instantiate the class model and expose modelling errors. |

## Part B — Model answers

**B1.** Use case (scope and actors) and component or deployment diagram (how it is put together)
— or a class diagram for the core domain if the system is data-centric. Leave out: full class
diagrams of everything, activity diagrams for every workflow, and any diagram you cannot verify
against code. Justify by audience: a newcomer needs scope and structure first; detail diagrams
rot fastest.

**B2.** Problems: (a) no multiplicities means the reader cannot tell one-to-one from many-to-many,
which is the information needed to design a schema or a query; (b) no captions means the diagram
does not say what question it answers, so it cannot be reviewed or trusted. Ask first for the
multiplicities on the associations that touch persisted data, and for a one-line caption per
diagram.

**B3.** Participants: Student, DropUI/API, EnrolmentService, Policy (deadline), Database.
Messages: student → API `drop(enrolmentId)`; API → service `drop`; service → policy
`isBeforeDeadline(now)`; `alt` true: service → DB `UPDATE status='dropped'`, DB → service ok,
service → API ok, API → student `204`; `else` false: service → API `DeadlinePassed`, API →
student `409` with a problem body. Award marks for the alternative and the policy participant.

**B4.** Nine states usually means the object has more than one responsibility, or states are
modelling *events* rather than conditions (e.g. `EmailSent` as a state). Check: (a) can two states
be merged? (b) are some "states" really attributes? (c) does any transition bypass the rules?
Consider splitting into `Enrolment` and `GradeRecord`.

**B5.** Aggregation (hollow diamond) adds a claim about lifetime that is usually not true or not
needed. If the part can exist independently and no code cares, a plain association communicates
the same and is less likely to be wrong. Over-use is a problem because readers treat the diamond
as a statement about ownership and deletion semantics; if the code does not implement that, the
model misleads.
