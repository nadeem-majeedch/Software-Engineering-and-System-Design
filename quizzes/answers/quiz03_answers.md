# Quiz 03 — Answer Key (instructor only)

## Part A

| Q | Answer | Why / misconception |
|---|---|---|
| 1 | **b** | SRP is about actors/reasons to change, not size. |
| 2 | **b** | Every new type edits tested code; OCP wants extension. (SRP is also arguable but OCP is direct.) |
| 3 | **b** | The subtype cannot be used where the parent is expected. |
| 4 | **b** | ISP is about client dependency, not one-method interfaces. |
| 5 | **b** | The policy owns the abstraction; adapters implement it. |
| 6 | **b** | Knowledge, not text. |
| 7 | **b** | Duplicated text with different change reasons is not duplication of knowledge. |
| 8 | **b** | Hidden behaviours; `process(x, True)` is unreadable at the call site. |
| 9 | **b** | YAGNI targets speculative generality. |
| 10 | **b** | Cost/benefit; SOLID is for change, not a virtue scale. |

## Part B — Model answers

**B1.** Violations: SRP (four actors: infrastructure, DBA, tax authority, communications), DIP
(policy imports a driver), and arguably OCP/ISP for SQL building. Order: (1) extract a
`InvoiceRepository` port and move SQL into an adapter (DIP, biggest testability win); (2) extract
`TaxCalculator` (SRP, and it becomes unit-testable with Decimal values); (3) extract a
`Notifier` port for email, with an in-memory double in tests. Full marks for order justified by
risk/testability, not just a list.

**B2.** It is OCP *only if* new discount types require no edit to existing code and the variation
is real. Questions to ask: (a) have we seen a second variation, or is this speculative? (b) does
the base class have a contract (e.g. never returns more than the total) or is it a bag of
overrides? (c) where is the type selected — if selection is a growing `if/elif`, OCP has moved,
not been achieved. Award marks for requiring a real variation point.

**B3.** ISP. Cost: every new test must stub 12 irrelevant methods, tests become brittle, and the
interface change ripples into all doubles. Fix: split into `Reader`, `Writer`, `BulkLoader`
interfaces and have the fake implement only `Reader`. Mention that a fake (working in-memory
implementation) can be better than a 14-method stub.

**B4.** Expect three extracted functions matching the comment blocks (e.g. validate, compute,
persist), each named for *what* it does, which makes the "what" comments redundant. Comments that
must survive explain *why*: a business rule's origin, a workaround for a library bug, a
deliberate rounding choice. Deleting a why-comment loses knowledge.

**B5.** Add **characterisation tests** around current observable behaviour (including the bugs
you find), then refactor, then fix the bugs deliberately with tests that express the intended
behaviour. "Add a test first" fails when the behaviour is unknown or the code is untestable due
to hidden dependencies; in that case extract a seam first (inject the dependency), then
characterise. Full marks for acknowledging the ordering problem.
