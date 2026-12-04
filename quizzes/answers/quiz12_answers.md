# Quiz 12 — Answer Key (instructor only)

## Part A

| Q | Answer | Why |
|---|---|---|
| 1 | **b** | 500 × 0.040 = 20. |
| 2 | **b** | L = λW; W triples, λ constant → L triples. |
| 3 | **b** | Index/plan first; sharding is last. |
| 4 | **b** | Bounded key movement on rebalancing. |
| 5 | **b** | 0.9 × 2 + 0.1 × 100 = 11.8 ms. |
| 6 | **b** | Window shifts under concurrent writes. |
| 7 | **b** | Capacity mismatch; a bigger queue only delays the failure. |
| 8 | **b** | Only when one node cannot cope. |
| 9 | **b** | 0.999³ ≈ 0.997. |
| 10 | **b** | Recovery point objective = acceptable data loss. |

## Part B — Model answers

**B1.** Actions/day = 25 000 × 40 = 1 000 000. Writes/s average = 1 000 000 / 86 400 ≈ 11.57.
Reads = 19 × writes ≈ 219.8/s. Peak writes ≈ 34.7/s, peak reads ≈ 659.7/s. Storage =
1 000 000 × 1 KB = 1 GB/day ≈ 365 GB/year. Conclusion: one indexed database and a cache handle
this; the design problem is the registration-week spike, not average load.

**B2.** (a) Low hit ratio — measure hits/misses; (b) cache lookup itself is slow (large values,
network hop) — measure cache-only latency; (c) invalidation causing frequent misses or a
thundering herd on expiry — measure miss rate over time and request coalescing. A fourth: the
cache adds a serialisation cost (JSON encode/decode) — measure CPU per request.

**B3.** (1) Add the missing index — removes full scans, cheapest and largest win; (2) fix N+1
queries — reduces query count per request; (3) add a cache for the hot read path — removes load
from the database, introduces staleness; (4) add read replicas — increases read capacity, adds
replication lag; only then consider sharding. Each action should be measured before the next.

**B4.** All buyers read `available = 10`, most pass the check, and stock goes negative or orders
exceed inventory. Fix: a conditional update in one statement
(`UPDATE stock SET taken = taken + 1 WHERE sku = ? AND taken < capacity`) so the check and the
write are atomic. An application lock is wrong because there are multiple processes/replicas, so a
process-local lock does not exclude them, and a distributed lock adds a dependency and a new
failure mode for a problem the database already solves.

**B5.** Minimum: two application replicas in different zones behind a load balancer with health
checks, a database with synchronous or quorum replication to a standby in the second zone
(promotion tested), and object storage/replicated state outside the zone. The two numbers: **RTO**
(how long until service is restored) and **RPO** (how much committed data may be lost) — both must
be stated, because they determine whether replication can be asynchronous.
