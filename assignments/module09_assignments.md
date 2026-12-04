# Module 09 — Assignments

---

## Assignment 9.1 — Quality Attributes and Architecture Choice (basic)

**Time:** 3 hours · **CLO6** · **Deliverable:** `a91.md`

### Scenario

A department needs a **lab equipment booking** system: 400 users, bookings in one-hour slots, staff
approve long bookings, an audit trail is required by the safety office.

### Tasks

1. **Attributes (3 marks).** Write the four most important quality attributes with measures, and
   rank them. Justify the ranking against the scenario (safety audit is a legal requirement).
2. **Two styles (3 marks).** Sketch two architectures (e.g. layered monolith vs a split with a
   separate audit service). Draw both and compare against your four attributes in a table.
3. **Choose (2 marks).** Choose one, and state the attribute you are sacrificing most.
4. **ADR (2 marks).** Write one ADR for the choice, with a negative consequence and two
   alternatives.

### Rubric

| Criterion | Marks | Full marks |
|---|---|---|
| Attributes with measures | 3 | ranking justified by the scenario |
| Two styles compared | 3 | comparison is per-attribute, not general |
| Choice | 2 | names the sacrifice |
| ADR | 2 | alternatives and a real negative |

---

## Assignment 9.2 — Architecture Kata: Notification Preferences (advanced)

**Time:** 5 hours · **CLO6** · **Deliverable:** `a92/` (code + docs)

### Scenario

Users choose how they are notified (email, SMS, in-app, digest). Preferences are per event type,
with quiet hours. Rules change frequently; the marketing team wants to add channels without
engineering.

### Tasks

1. **Decompose (2 marks).** Decide the components (preference store, rule evaluation, channel
   dispatch) and where the boundaries are. Justify with a change scenario ("marketing adds push").
2. **Implement (3 marks).** A working implementation with at least: preference lookup, quiet-hours
   rule with an injected clock, and two channels behind an interface.
3. **Two structures (2 marks).** Implement the dispatch step twice — direct call, then via an event
   — and compare them on: adding a channel, failure isolation, latency, and debugging.
4. **ADR + diagram (3 marks).** One ADR for the chosen dispatch style, a component diagram, and a
   short note on which quality attribute drove the choice.

### Rubric

| Criterion | Marks | Full marks |
|---|---|---|
| Decomposition | 2 | boundaries survive the stated change |
| Implementation | 3 | rules correct, clock injected, channels pluggable |
| Comparison | 2 | four dimensions, honest about debugging cost |
| ADR + diagram | 3 | consistent with code; attribute named |

### Extension

Add a "quiet hours" edge case across time zones and explain how you would test it deterministically.
