# UML Diagram Reference

UML 2.5 has 14 diagram types; this course uses the seven that earn their keep. Diagrams are
**models for communication**, not documentation for its own sake: a diagram that nobody
updates is worse than no diagram.

## Which diagram for which question

| Question you are answering | Diagram |
|---|---|
| Who uses the system, and for what? | use case |
| What are the types, and how do they relate? | class |
| What happens over time between objects? | sequence |
| What is the workflow, with decisions? | activity |
| What states can one object be in? | state machine |
| How is the system decomposed into components? | component |
| Where does it run? | deployment |
| How is the code organised into packages? | package |

## 1. Use case

**Purpose:** scope and actors. **Notation:** stick figure (actor), ellipse (use case),
system boundary rectangle, `«include»` (always), `«extend»` (conditional).

```plantuml
@startuml
left to right direction
actor Student
actor Faculty
rectangle "University System" {
  Student --> (Enrol in section)
  Student --> (View transcript)
  Faculty --> (Record grade)
  (Enrol in section) ..> (Check capacity) : <<include>>
  (Record grade) ..> (Notify student) : <<extend>>
}
@enduml
```

Rules that matter: actors are **roles**, not people; a use case is a goal, not a step
("Enrol in section", not "Click enrol"); `include` is mandatory behaviour, `extend` is
optional.

## 2. Class

**Purpose:** static structure. **Notation:** class box (name, attributes, operations),
visibility `+ - # ~`, relationships with multiplicity.

```mermaid
classDiagram
    class Student { +str id; +str name }
    class Enrolment { +str id; +date created }
    class Section { +str id; +int capacity }
    Student "1" --> "0..*" Enrolment
    Section "1" --> "0..*" Enrolment
```

| Relationship | Notation | Meaning | Code |
|---|---|---|---|
| Association | plain line | knows/uses | field or parameter |
| Aggregation | hollow diamond | has-a, part can outlive | collection field |
| Composition | filled diamond | owns, part dies with whole | field created inside |
| Generalization | hollow triangle | is-a (inheritance) | `class B(A)` |
| Realization | dashed + hollow triangle | implements interface | `class X(Protocol)` |
| Dependency | dashed arrow | uses temporarily | import/parameter |

**Multiplicity:** `1`, `0..1`, `*`, `1..*`, `0..*`, `2..5`. Read it from the *other*
end: "one student has 0..* enrolments".

**The aggregation/composition distinction is often over-argued.** If the domain does not
care about lifetime, use a plain association; mislabelled diamonds add noise.

## 3. Sequence

**Purpose:** message order, including alternatives and loops.

```mermaid
sequenceDiagram
    actor S as Student
    participant A as API
    participant D as Database
    S->>A: POST /enrolments
    A->>D: INSERT enrolment
    alt duplicate
        D-->>A: constraint violation
        A-->>S: 409 Conflict
    else ok
        D-->>A: id
        A-->>S: 201 Created
    end
```

Elements: lifeline, activation bar, synchronous (filled arrow), asynchronous (open arrow),
return (dashed), `alt/else`, `loop`, `opt`, `par`, note.

Use it for **one scenario**, not all of them. Ten diagrams beat one diagram with ten
alternatives.

## 4. Activity

**Purpose:** workflow and concurrency. **Notation:** rounded action, diamond decision,
fork/join bars, start (filled circle), end (ring).

```mermaid
flowchart TD
    A([start]) --> B[Validate request]
    B --> C{Seats available?}
    C -->|no| D[Return 409]
    C -->|yes| E[Create enrolment]
    E --> F([end])
    D --> F
```

## 5. State machine

**Purpose:** the lifecycle of **one** object. **Notation:** rounded state, arrow with
`event [guard] / action`.

```mermaid
stateDiagram-v2
    [*] --> Draft
    Draft --> Submitted: submit()
    Submitted --> Graded: recordGrade()
    Submitted --> Draft: withdraw()
    Graded --> [*]
```

If an object has more than ~8 states, the model is usually wrong, or the object has too
many responsibilities.

## 6. Component

**Purpose:** logical decomposition and interfaces.

```mermaid
flowchart LR
    subgraph App
        API[REST API] --> SVC[Domain services]
        SVC --> REPO[Repositories]
    end
    REPO --> DB[(Database)]
```

## 7. Deployment

**Purpose:** physical/logical nodes and what runs on them: hosts, containers, artefact
instances, communication paths. Include protocol and port on the arrow — that is the
information people actually need during an incident.

```mermaid
flowchart LR
    B[Browser] -->|HTTPS 443| N[nginx]
    N -->|HTTP 8000| U[uvicorn ×2]
    U -->|TCP 5432| P[(PostgreSQL)]
```

## 8. Package

**Purpose:** code organisation and allowed dependencies. Draw the **dependency rule**: an
arrow means "may import". A cycle is a design smell.

## PlantUML vs Mermaid

| | PlantUML | Mermaid |
|---|---|---|
| Rendered by | PlantUML server or local jar | GitHub, GitLab, MkDocs, many editors |
| UML fidelity | high (all 14 types, precise notation) | good for the common subset |
| Setup | one dependency (Java or a service) | none for supported platforms |
| Best for | formal UML in assessed work | inline documentation |

**Course rule:** use Mermaid for inline explanation (it renders where students read), and
PlantUML for the formal model package in the capstone (`diagrams/plantuml/`).

## Review checklist

- [ ] Every diagram answers one question that text cannot answer as clearly
- [ ] Names match the code exactly (`Enrolment`, not `Enrollment` in one place)
- [ ] Multiplicity is present and correct
- [ ] The diagram is generated from a text source kept in version control
- [ ] A caption states the scenario and the assumptions
- [ ] It is updated in the same commit as the code it describes
