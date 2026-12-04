# Phase 7 — Diagram Verification

Both diagram formats were **actually rendered** in this audit. The implementation phase could not
do this (no Java) and said so; that gap is now closed, and one defect was found in the process.

## 1. PlantUML

**Setup.** No system-wide install. A portable Temurin JRE 17 and `plantuml-1.2024.8.jar` were
downloaded into the system temp directory and run from there:

```bash
java -Dfile.encoding=UTF-8 -jar plantuml.jar -tpng -charset UTF-8 -o out diagrams/plantuml/*.puml
```

**Result.** 4/4 rendered, exit code 0, no warnings on stderr; each PNG was opened and inspected.

| File | Renders | Notation check | Consistency with the course |
|---|---|---|---|
| `capstone-usecase.puml` | yes | actors, system boundary, `<<include>>`/`<<extend>>` with the arrow pointing from the extending to the base use case | matches SE05 §4.3 and the capstone brief's six goals |
| `capstone-class.puml` | yes | multiplicities on every persisted association, association class with note, realization for the repository interface | names match `app.py`, with the two notes below |
| `capstone-sequence-enrol.puml` | yes | lifelines, activations, nested `alt` for duplicate and capacity, numbered messages | matches ADR-002 and the 201/409 contract |
| `capstone-deployment.puml` | yes | nodes, components, protocols and ports on every link, read-replica note | matches the deployment intent; the outbox worker is labelled "planned, M4", consistent with ADR-004 |

**Two inaccuracies found (Low, not changed).**

1. In the sequence diagram, messages 5, 7 and 10 (`active_enrolment`, `ROLLBACK`, `active_count`)
   are drawn from `EnrolmentService` to the `DB` lifeline, crossing the `Repository` lifeline.
   Architecturally they belong to the repository; the diagram's own caption says the repository
   owns SQL. Readable, but a student copying it would put SQL in the service layer.
2. In the class diagram, `Grade "1" --> "0..*" GradeAudit : records` models the audit as hanging
   off `Grade`, while the schema keys `grade_audit.enrolment_id → enrolment`. Both readings are
   defensible (audit rows are written together with the grade), but the FK is to the enrolment.

These were left alone deliberately: the audit's mandate is to stabilise, not to re-style diagrams,
and neither error changes the meaning a reader takes away. Both are recorded here and in
KNOWN_LIMITATIONS so an instructor can correct them in one edit.

## 2. Mermaid

**Setup.** `@mermaid-js/mermaid-cli` (mermaid 11) installed into the system temp directory;
Chromium bundled by the package. Nothing added to the repository.

**Result.** 3/3 standalone sources and 7/7 inline blocks extracted from the documentation render.
Seven is every Mermaid block in `docs/` — one in `course/modules.md`, six in
`uml-diagram-reference.md`.

```text
=== capstone-architecture ===  exit=0
=== saga-order ===             exit=0
=== quorum-overlap ===         exit=0
modules-0.mmd                          OK
uml-diagram-reference-0..5.mmd         OK (6/6)
```

**Semantic review of the rendered output.**

- `capstone-architecture.mmd` — layers (Edge / Application / Data), read path and write path called
  out as dashed callouts with class-filled boxes; arrows enter `Routers` and fan out to `Auth` and
  domain services, which is the dependency direction the text claims.
- `saga-order.mmd` — one scenario with nested `alt` for out-of-stock and for a declined payment,
  compensations (`release`) drawn after the failure branch, at-least-once publication noted. This
  is the correct shape for a saga: every forward step has a named compensation.
- `quorum-overlap.mmd` — two cases side by side, N=3/W=2/R=2 (overlap `r2`) and N=5/W=2/R=2 (no
  overlap), which is exactly the `R + W > N` argument in SE11.

**Cosmetic issue.** In `saga-order.mmd` the autonumber circles for steps 8–10 sit on top of the
`state=cancelled (reason)` label. It renders, it is legible, and it is not worth editing the
source for.

## 3. Mermaid on the built site (previously "not verified")

The site emits `<pre class="mermaid"><code>flowchart LR …</code></pre>`; Material's bundle fetches
`mermaid@11.17.2` from unpkg on demand. In the live page `window.mermaid.render()` returned an
18 369-character SVG for a sample diagram, and the network log shows the mermaid bundle loading
with `200`.

The first inspection showed an empty `.mermaid` element, which looked like a defect. It was not:
the automation browser pauses timers, so Material's deferred render never ran. With the library
invoked explicitly, rendering succeeds. **Stated honestly:** the diagrams were verified to parse
and to render through the same library the site loads; the site's own deferred rendering was not
observed pixel-for-pixel in a normal (non-paused) browser session.

## 4. Where the diagrams are used

| Diagram | Referenced from | Rendered for the reader by |
|---|---|---|
| 4 PlantUML | `diagrams/README.md`, capstone brief, SE05 | nothing automatic (source only) |
| 3 Mermaid files | `diagrams/README.md`, capstone brief | GitHub, and MkDocs (see §3) |
| 7 inline Mermaid blocks | `docs/course/modules.md`, `docs/uml-diagram-reference.md` | MkDocs |
| Mermaid inside notebooks | SE02–SE13 | GitHub's notebook renderer, not MkDocs |

**Gap worth naming.** PlantUML diagrams are not published anywhere automatic: a reader of the
site never sees them, and `.puml` files do not render on GitHub. Rendering them in CI into
`docs/assets/diagrams/` would fix that; it is a recommendation, not a defect.
