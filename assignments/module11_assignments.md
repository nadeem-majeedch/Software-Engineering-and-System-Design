# Module 11 — Assignments

---

## Assignment 11.1 — Consistency Model per Operation (basic)

**Time:** 3 hours · **CLO7** · **Deliverable:** `a111.md`

### Scenario

A university app has these operations: view the course catalogue; enrol in a section; view your
enrolment list; view your transcript; staff view section occupancy; receive a notification.

### Tasks

1. **Classify (3 marks).** For each operation, choose the weakest sufficient consistency model
   (eventual, read-your-writes, causal, linearizable) and justify in one sentence. "Linearizable
   everywhere" is not acceptable.
2. **Consequences (3 marks).** For each operation where you accepted weaker consistency, describe the
   user-visible anomaly that becomes possible and how the UI makes it honest.
3. **Mechanism (2 marks).** For the two operations needing the strongest guarantee, name the
   mechanism (leader read, quorum, fencing, version check) and its cost.
4. **CAP statement (2 marks).** Write a correct two-sentence explanation of what your system does
   during a partition, for one of the strong operations.

### Rubric

| Criterion | Marks | Full marks |
|---|---|---|
| Classification | 3 | weakest sufficient, justified |
| Anomalies made honest | 3 | specific UI consequence |
| Mechanisms | 2 | named with cost |
| CAP statement | 2 | partition-specific, no "pick two of three" |

---

## Assignment 11.2 — Idempotency and Exactly-Once Effects (advanced)

**Time:** 4 hours · **CLO7** · **Deliverable:** `a112/` + `a112_report.md`

### Scenario

A payment webhook is delivered at least once, sometimes twice within a second, sometimes after a
restart. Your handler must produce exactly one effect per event.

### Tasks

1. **Implement (3 marks).** A handler with an idempotency table, the effect and the record in one
   transaction, and a stable event id. Include a `crash()` seam that can fail between the effect and
   the commit.
2. **Prove (3 marks).** Tests: three deliveries → one effect; crash before commit → no effect and a
   successful retry; crash after commit → no duplicate. Show the effect count in each case.
3. **Concurrency (2 marks).** Two deliveries arrive simultaneously on two threads. Explain and
   implement what makes only one apply (unique constraint, `ON CONFLICT DO NOTHING`, row lock).
4. **Report (2 marks).** Explain why in-memory dedupe fails, and what "exactly once" means here in
   one precise sentence.

### Rubric

| Criterion | Marks | Full marks |
|---|---|---|
| Implementation | 3 | atomic record + effect |
| Proof by test | 3 | three scenarios with effect counts |
| Concurrency | 2 | mechanism correct, not a sleep |
| Report | 2 | precise definition, memory failure explained |

### Extension

Add a retry budget and a dead-letter path; explain what an operator does with a poisoned event.
