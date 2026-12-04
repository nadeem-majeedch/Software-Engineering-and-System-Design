# Quiz 04 — Answer Key (instructor only)

## Part A

| Q | Answer | Why / misconception |
|---|---|---|
| 1 | **b** | Vocabulary plus documented consequences; patterns are not copy-paste code. |
| 2 | **b** | One product vs a family that must be consistent. |
| 3 | **b** | Interchangeable algorithms selected by the caller. |
| 4 | **b** | Transitions are internal to the object. |
| 5 | **b** | Same interface, added behaviour. (Proxy controls access.) |
| 6 | **a** | Signature conversion. |
| 7 | **b** | Access control (lazy, remote, protective). |
| 8 | **b** | Hidden dependency and shared mutable state. |
| 9 | **a** | Encapsulates a request/partially applied call. |
| 10 | **b** | No variation point → indirection without benefit. |

## Part B — Model answers

**B1.** Strategy (a `Formatter` interface with `render(report)`), selected by a registry. Adding
PDF/4th format = one new class plus one registry entry; no existing code changes (OCP). Cost: one
more indirection and a selection mechanism; total effort is small because formats are
independent. If formats shared a skeleton with different steps, Template Method would be the
alternative — mention it for extra credit.

**B2.** Problems: (a) tests share state — one test's data leaks into the next, causing
order-dependent failures; (b) you cannot substitute a test database or a fake without mutating
global state, and parallel tests race. Alternative: dependency injection (pass a session/engine
into the class, create a fresh one per test), with the composition root constructing the real
one once in production.

**B3.** Example: `DiscountStrategy` is chosen by the caller (billing job decides "student" vs
"staff") and does not change itself. `SubscriptionState` (trial → active → past_due → cancelled)
changes as events arrive; the object transitions itself via `on_payment_failed()`. In Strategy
the client decides; in State the object decides.

**B4.** Candidates: Strategy (one class per format) and Template Method (shared skeleton,
overridable steps). If formats share most structure (header, totals, footer) and differ in a few
steps, Template Method (or a shared function taking step callables) reduces duplication. If
formats diverge substantially, Strategy. Full marks for choosing based on the "share most of the
structure" condition given.

**B5.** For: it is a cheap seam; adding a second listener later requires no change to the
subject, and it makes testing easier (record events). Against: with one listener it is
indirection and an extra failure mode (listener errors, ordering, leaks); a direct call is
clearer. Accept it if a second listener is genuinely planned *and* the subject already needs to
be testable in isolation — otherwise YAGNI.
