# Quiz 11 — Distributed Systems

**Module 11 · 10 MCQs + 5 scenario questions · 20 minutes · Open book**

## Part A — Multiple choice

**1.** CAP theorem says that **during a network partition** a system must choose between:
(a) latency and throughput (b) consistency and availability (c) durability and cost
(d) replication and sharding

**2.** With N = 5, W = 2, R = 2, a read and a write quorum:
(a) always overlap (b) may not overlap (c) require N = 3 (d) guarantee linearizability

**3.** `R + W > N` guarantees:
(a) strong consistency (b) that the read set intersects the write set (c) low latency
(d) no stale reads ever

**4.** A client updates its profile and immediately sees the old value. This is a violation of:
(a) causal consistency (b) read-your-writes (c) monotonic reads (d) linearizability only

**5.** Exactly-once delivery across a network is:
(a) standard (b) not achievable end to end; approximated with at-least-once + idempotency
(c) provided by TCP (d) guaranteed by queues

**6.** A leader loses its lease, pauses, then resumes and writes. The correct defence is:
(a) a longer timeout (b) a fencing token checked by the storage (c) a bigger quorum (d) retrying
the write

**7.** Recording an idempotency key **after** applying the effect is unsafe because:
(a) it is slower (b) a crash between the effect and the record allows a duplicate on redelivery
(c) the key may be reused (d) it breaks HTTP

**8.** Replication lag can cause a replica read to:
(a) fail always (b) return stale data with no error (c) block until fresh (d) return 500

**9.** A thundering herd after an outage is best mitigated by:
(a) more retries (b) exponential backoff with jitter and a retry budget (c) longer timeouts
(d) removing the circuit breaker

**10.** Which pair is correctly matched?
(a) partition → data sharding (b) partition → nodes cannot communicate (c) quorum → encryption
(d) consensus → caching

## Part B — Scenario questions

**B1.** A ticket site sells 10 seats to 40 concurrent buyers. The code reads `available`, checks
`> 0`, then writes. Predict the outcome, and give two correct implementations with their costs.

**B2.** Explain why a lock alone does not prevent two nodes from writing as leader after a pause,
and what fencing adds.

**B3.** Your event consumer sometimes processes the same event twice. Describe where you would put
the deduplication record and why its placement matters.

**B4.** A product page must show the latest price; the analytics dashboard can be an hour stale.
Justify the two consistency choices and the mechanism for each.

**B5.** A teammate says "we use a quorum, so we are strongly consistent". Correct the statement in
two sentences, naming what is still missing.
