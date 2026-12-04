# Final Examination — Marking Guide (instructor only)

## Section A (10 marks, 1 each)

| Q | Answer | Note |
|---|---|---|
| A1 | b | A measure plus a load/condition; priority alone is not enough. |
| A2 | a | Development phase ↔ test level. |
| A3 | b | Strengthened precondition breaks substitutability. |
| A4 | c | Listener error isolation and ordering. |
| A5 | c | Valid request, conflicting state. |
| A6 | b | Execution only. |
| A7 | b | The inside owns the port. |
| A8 | b | 2PC impractical across services. |
| A9 | b | Consistency vs availability during a partition. |
| A10 | b | Burst 20, sustained 10/s. |

## Section B (30 marks, 6 each)

**B1.** Verification = built to spec; validation = meets the real need. Activities: verification —
unit/system tests against requirements, review against the specification; validation — user
acceptance testing with the registrar, pilot in one department. Award 3 for the distinction with a
correct example each, 3 for activities that are clearly one or the other.

**B2.** `L = λW`. 800 × 0.025 = 20 concurrent requests. At 200 ms: 800 × 0.2 = 160 concurrent.
Consequence: a pool sized for 20 will queue; either provision 160 or reduce latency. Full marks
require the second calculation and the provisioning consequence.

**B3.** POST is not idempotent, and clients retry after timeouts. Store the key with the resulting
response (status, body, resource id), scoped to the authenticated principal, for a bounded window
(e.g. 24 h), recorded in the same transaction as the order. A replay returns the **stored** response
(same 201 and `Location`), not a new order; an in-flight duplicate gets 409/202. Award 2 for
idempotency rationale, 2 for what is stored, 2 for replay semantics.

**B4.** Authentication = identity; authorisation = permission. The role must come from the verified
token claims because body/query parameters are attacker-controlled — the attack is **mass
assignment** (privilege escalation by adding `role: "faculty"`). Full marks require naming mass
assignment and the defence (`extra="forbid"` plus token-derived role).

**B5.** Scalability = performance maintained as load grows (latency at 10× QPS); availability =
fraction of time usable (99.9 % = 43 min/month); reliability = correct behaviour over time (error
rate, MTBF); performance = speed at a given load (p95 latency). 1.5 marks each for a correct
distinction with a measurement.

## Section C1 (30 marks)

- **(a) 8 marks:** four scenarios, 2 each: all six fields present and the measure verifiable. Deduct
  1 per missing field, 1 per unverifiable measure ("fast", "secure").
- **(b) 10 marks:** two architectures (4), comparison table against the four attributes (4), honest
  costs (2). A comparison that lists technologies without mapping to attributes earns ≤ 4.
- **(c) 6 marks:** a choice (2), justification tied to the attributes (2), the sacrificed attribute
  named (2). "Both" or "hybrid" without specifics earns 0 for this part.
- **(d) 6 marks:** context, decision, consequences including a negative, two alternatives. Deduct 1
  per missing element; a "consequences" section that lists only benefits loses 2.

## Section C2 (30 marks)

- **(a) 8 marks:** 40 000 sessions / 600 s ≈ 67 sessions/s; ×80 KB ≈ 5.3 MB/s egress. Accept a peak
  factor (e.g. the first 60 s carrying 40 % of sessions → ~267/s, ~21 MB/s) if stated. Deduct for
  unlabelled assumptions; the arithmetic must be visible.
- **(b) 8 marks:** CDN for static assets and cacheable public pages; cache results pages briefly
  (short TTL) but **not** authenticated transcripts; database read replicas for the burst; state
  the privacy constraint (personal data, `Cache-Control: private`). A design that caches personal
  data publicly loses 4.
- **(c) 8 marks:** two bottlenecks computed (origin workers, database reads, or egress), with the
  cheapest fix each (cache, replicas, pagination, pre-warming). Assertions without numbers earn ≤ 3.
- **(d) 6 marks:** two failures (CDN cold start / database saturation / login storm), symptom,
  mitigation. 3 each.

## General marking rules

- Arithmetic errors: award method marks (up to half) if the approach is correct.
- Unlabelled assumptions: deduct 1 per estimate question, not per assumption.
- Contradictions between sections (e.g. C2 designs a cache that C1 said was unnecessary) are not
  penalised unless they contradict the *stated requirements*.
- Cap at 100; record any cap applied.
