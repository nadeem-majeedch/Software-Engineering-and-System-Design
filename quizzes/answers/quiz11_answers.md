# Quiz 11 — Answer Key (instructor only)

## Part A

| Q | Answer | Why |
|---|---|---|
| 1 | **b** | CAP is about the partition case only. |
| 2 | **b** | 2 + 2 = 4 is not > 5, so no guaranteed overlap. |
| 3 | **b** | Set intersection only; not linearizability. |
| 4 | **b** | Read-your-writes. |
| 5 | **b** | Requires idempotent consumers. |
| 6 | **b** | Fencing at the storage layer. |
| 7 | **b** | Crash window creates a duplicate effect. |
| 8 | **b** | Silent staleness. |
| 9 | **b** | Jitter + budget. |
| 10 | **b** | Partition = loss of communication. |

## Part B — Model answers

**B1.** Check-then-act lets several buyers pass the check, so the stock is oversold (the notebook
measured 16 sold from 10). Implementations: (a) atomic conditional update
`UPDATE seats SET taken = taken + 1 WHERE event = ? AND taken < capacity` — correct, one round
trip, serialises writers on the row (cost: contention on hot rows); (b) optimistic version + retry
loop — correct with retries, wastes work under contention and requires a retry budget. A third:
serialise per event through a queue/worker (cost: added latency and infrastructure).

**B2.** A lease can expire while the holder is paused (GC, VM migration), so it resumes believing
it is still leader. A lock cannot detect this without contacting the lock service on every write.
A fencing token is a monotonic number issued with the lock; every write carries it, and storage
rejects any write with a token lower than the last accepted one. Fencing moves the check to the
resource, which is the only place that sees every write.

**B3.** In the same transaction as the effect — an `processed_events(event_id PRIMARY KEY)` insert
plus the state change, so either both commit or neither does. Placement matters because a record
written in a separate transaction (or in memory) leaves a crash window in which the effect is
applied but not recorded, and redelivery applies it again.

**B4.** Price: strong/linearizable reads (route to the leader, or read with a version check) because
a wrong price is a financial and legal problem. Analytics: eventual consistency with an hourly
batch or stream, because staleness has no user consequence and the read volume would otherwise hit
the primary. Mechanism: leader reads (or a cache invalidated on write) for price; a scheduled
aggregate/read model for analytics.

**B5.** Correct version: a quorum guarantees that the read set intersects the write set, which is
necessary but not sufficient for strong consistency. It still needs conflict resolution for
concurrent writes, read repair or anti-entropy to converge replicas, and a way to order operations
(versions/causality) if you want linearizable behaviour.
