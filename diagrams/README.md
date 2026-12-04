# Diagrams

All diagrams are **source text**, kept in version control and reviewed like code. Two formats:

| Folder | Format | Rendered by | Used for |
|---|---|---|---|
| `plantuml/` | PlantUML (`.puml`) | PlantUML jar/server, or the VS Code PlantUML extension | formal UML in assessed work |
| `mermaid/` | Mermaid (`.mmd`) | GitHub, GitLab, MkDocs Material | inline documentation that renders where students read |

## Index

### PlantUML (formal UML)

| File | Diagram | Scenario |
|---|---|---|
| `capstone-usecase.puml` | Use case | University platform: student, faculty, registrar |
| `capstone-class.puml` | Class | Domain model with association class and multiplicities |
| `capstone-sequence-enrol.puml` | Sequence | Enrolment with capacity/duplicate alternatives |
| `capstone-deployment.puml` | Deployment | Nodes, artefacts, protocols |

### Mermaid (inline)

| File | Diagram | Scenario |
|---|---|---|
| `capstone-architecture.mmd` | Component/flow | Layered system with read and write paths |
| `saga-order.mmd` | Sequence | Order saga with compensations |
| `quorum-overlap.mmd` | Flow | Quorum read/write overlap for `R + W > N` |

## Rendering

PlantUML (requires Java and the jar):

```bash
java -jar plantuml.jar diagrams/plantuml/*.puml -tsvg -o ../rendered
```

Mermaid renders automatically on GitHub and in the MkDocs site (the site config enables the
Mermaid custom fence). To render locally without the site:

```bash
npx -y @mermaid-js/mermaid-cli -i diagrams/mermaid/saga-order.mmd -o diagrams/rendered/saga-order.svg
```

Neither tool is required to study the course: every diagram is also embedded as text in the
relevant notebook or lab, where GitHub renders the Mermaid version.

## Conventions used in this repository

1. **Names match the code exactly** (`Enrolment`, not `Enrollment` in one place and not the
   other).
2. **Multiplicity on every association** that touches persisted data.
3. **A caption** in the consuming document states the question the diagram answers.
4. **Protocols and ports on deployment links** — that is the information needed during an
   incident.
5. **One scenario per sequence diagram**; alternatives belong in `alt` blocks, not in a second
   scenario.
6. **Regenerate or update in the same commit** as the code change, or delete the diagram. A
   stale diagram is worse than none.

## Adding a diagram

1. Create the `.puml` or `.mmd` source in the appropriate folder.
2. Add a row to the index table above.
3. Reference it from the document that explains it (notebook, lab, ADR or README).
4. Render it once and check the output before committing: source that parses can still be
   unreadable.
