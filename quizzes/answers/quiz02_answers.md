# Quiz 02 — Answer Key (instructor only)

## Part A

| Q | Answer | Why / misconception |
|---|---|---|
| 1 | **b** | Encapsulation is about invariant-preserving boundaries, not access modifiers. Getters/setters that expose mutable state provide no encapsulation. |
| 2 | **b** | LSP: a caller holding a `Rectangle` cannot rely on `set_width`/`set_height` independently. |
| 3 | **b** | Class attributes are shared; mutable shared state is a classic bug. |
| 4 | **b** | Line items have no life without the order. (c) and (d) are associations; (a) is a value attribute. |
| 5 | **b** | Cohesion is about belonging together, not size. |
| 6 | **b** | Every caller now depends on the new signature: interface coupling. |
| 7 | **b** | Overriding or structural typing (`Protocol`); multiple inheritance is not required. |
| 8 | **b** | Immutability makes value objects safe to share and hash. |
| 9 | **b** | Nominal vs structural. Both can declare methods; ABCs can be instantiated if no abstract methods remain. |
| 10 | **b** | Size is a hint; multiple actors and unrelated data are the actual signal. |

## Part B — Model answers

**B1.** Responsibilities: persistence (actor: DBA/infrastructure), computation (actor: the
business/finance), presentation (actor: whoever requests the format). Smallest useful split: a
repository for data access, a pure `ReportCalculator` taking rows and returning totals, and a
formatter. Testability improves because the calculator can be tested with literal rows and no
database, and the formatter with literal totals.

**B2.** If `Student.enrol()` is documented to succeed for any student with a free seat, a subtype
that raises for unpaid fees strengthens the precondition and breaks callers that legitimately
hold a `Student`. Composition alternative: keep `Student` and add an `EnrolmentPolicy` (or a
`FeeStatus` collaborator) consulted by the enrolment service. Full marks require naming the
precondition rule.

**B3.** Boolean/flag parameters hide multiple behaviours in one function (low cohesion, a hidden
state space of 8 combinations, untestable combinations). Refactor: separate functions or a
strategy object passed in; replace `mode="fast"` with an explicit policy. Mention that the flags
are really a missing abstraction.

**B4.** The one-method interface (ISP). A reporting service should not depend on `delete`,
`migrate`, or `bulk_load` — it would have to stub them in tests and would be recompiled or
retested when they change. Note that a `Reader` interface is the honest contract; the full
repository is a server-side concern.

**B5.** The class is probably a namespace of functions rather than an object; it lacks cohesion
(LCOM / LCOM4 measures this). Options: convert to module-level functions, or find the state the
methods *should* share and make it explicit. If the methods operate on a parameter, they may
belong on that parameter's type (feature envy → move method).
