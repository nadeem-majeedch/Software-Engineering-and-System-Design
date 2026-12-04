# Distributed Systems Reference

## 1. The unavoidable facts

1. **The network is not reliable.** Messages are lost, duplicated, delayed and reordered.
2. **Latency is not zero**, and the tail dominates user experience.
3. **Clocks disagree.** You cannot order events across machines by wall-clock time.
4. **Partial failure is normal.** Some parts work while others do not, and you cannot
   always tell which.
5. **Everything is concurrent.** Two nodes can act on the same data simultaneously.

Every distributed-systems pattern is a response to one of these five.

## 2. Latency, throughput, concurrency

| Quantity | Meaning | Relation |
|---|---|---|
| Latency | time for one operation | — |
| Throughput | operations per second | `throughput = concurrency / latency` |
| Concurrency | operations in flight | Little's Law: `L = λW` |

Cross-datacentre round trips cost 60–150 ms; in-datacentre ~0.5 ms. A chatty design
multiplies the first by the number of calls; batching and caching are the mitigations.

## 3. Replication

| Model | Reads | Writes | Failure behaviour |
|---|---|---|---|
| Single-leader | from leader or followers | leader only | follower promotion may lose recent writes |
| Multi-leader | from local leader | local leader | write conflicts need resolution |
| Leaderless (quorum) | R replicas | W replicas | tunable consistency; conflicts possible |

**Quorums.** With `N` replicas, a write to `W` and a read from `R` overlap iff
`R + W > N`. That is *necessary and sufficient* for the read set to intersect the write
set — it does **not** by itself give linearizability (concurrent writes still need
conflict resolution and read repair).

**Replication lag** produces the classic anomalies:

| Anomaly | Symptom | Fix |
|---|---|---|
| Read-your-writes violated | user updates profile, still sees old | route that user's reads to leader, or pass a version token |
| Monotonic reads violated | time appears to go backwards | sticky replica per session |
| Consistent prefix violated | effects appear before causes | causal ordering, or read from leader |

## 4. Consistency models (ordered, weakest first)

| Model | Guarantee |
|---|---|
| Eventual | replicas converge if writes stop |
| Causal | causally related operations are seen in order |
| Read-your-writes | a client sees its own writes |
| Monotonic reads | a client never goes back in time |
| Linearizable | every operation appears atomic, in real-time order |

Stronger models cost latency and availability. **Choose per operation, not per system**: a
seat reservation may be linearizable while the seat map display is eventual.

## 5. CAP, stated correctly

**C**onsistency (linearizability), **A**vailability (every request to a non-failed node
gets a response), **P**artition tolerance (the system works despite dropped messages).

Since networks do partition, **P is not optional**. CAP therefore says: *during a partition
you must choose between consistency and availability*. It says nothing about the normal
case, and it does not mean "pick two of three".

A useful refinement is **PACELC**: if Partition → Availability or Consistency; Else →
Latency or Consistency. Most systems are "PC/EC" or "PA/EL", and the latency trade-off is
the one you make every day, without any partition at all.

## 6. Coordination

| Problem | Approach | Notes |
|---|---|---|
| Who is leader? | election with leases/terms | requires a quorum or a consensus service |
| Mutual exclusion | lease-based lock with fencing token | the token is the part people forget |
| Unique id | Snowflake-style (time + node) | clock skew must be handled |
| Configuration | consensus-backed store | small data, high read rate |

**Fencing tokens.** A lock alone does not prevent the old leader from writing after its
lease expires (a pause, not a crash). The storage must reject writes carrying a stale
token: `UPDATE ... WHERE token > current_token`. **Fencing is enforced at the resource, not
by the client.**

**Consensus** (Paxos, Raft) gives a replicated log with a single agreed order. Use it via a
system that implements it (etcd, Consul, ZooKeeper, a managed database's replication)
rather than implementing it.

## 7. Messaging

| Semantics | Meaning |
|---|---|
| At-most-once | may lose messages; never duplicates |
| At-least-once | never loses; may duplicate |
| Exactly-once | not achievable end-to-end across a network; achieved *within* a system via idempotency + transactions |

**Practical rule:** design for at-least-once delivery and make consumers idempotent.
Deduplicate on a message/event id stored transactionally with the effect.

Related: ordering (per-key ordering is usually enough), back-pressure (queue depth and
message age), and dead-letter queues.

## 8. Distributed transactions

Two-phase commit blocks on coordinator failure and is best avoided across services.
**Sagas** replace it: a sequence of local transactions with compensations, accepting
intermediate states and eventual consistency. Compensations must be idempotent and
retriable, and some actions cannot be compensated (an email sent) — design so that
irreversible steps happen last.

## 9. Failure modes worth naming

| Failure | Looks like | Mitigation |
|---|---|---|
| Crash-stop | node gone | replica promotion |
| Crash-recovery | node returns with stale state | replay log, catch up |
| Network partition | halves cannot talk | quorum, CP/AP choice |
| Gray failure | slow, not failing | timeouts, health based on success rate |
| Byzantine | node lies | usually out of scope; needs BFT |
| Thundering herd | retries stampede | jitter, backoff, load shedding |
| Retry storm | outage amplified | budgets and circuit breakers |
| Split brain | two leaders | quorum + fencing tokens |

## 10. Observability and reliability

- **SLO**: a target for a user-visible measure (99.9 % of enrolments < 400 ms).
- **Error budget**: 1 − SLO; spend it on releases, freeze when exhausted.
- **Four golden signals**: latency, traffic, errors, saturation.
- **Traces** with one id across services; **logs** with that id.
- **Chaos testing**: inject a dependency failure in staging and verify the degradation.

## 11. Worked intuition from the notebook (Module 11)

| Experiment | Result | Lesson |
|---|---|---|
| Leader/follower with lag | a follower read returned 40 while the truth was 39 | nothing errored; stale data is silent |
| Naive stock decrement | 16 units sold from a stock of 10 | check-then-act cannot be fixed by care |
| Optimistic version without retry | 1 of 40 reservations succeeded | correctness needs a retry loop |
| In-memory dedupe | duplicate applied twice after restart | dedupe state must be durable |
| Dedupe recorded after the effect | effect applied twice after a crash | record and effect in one transaction |
| Quorum table | `(5, 2, 2)` has no guaranteed overlap | `R + W > N` is a design check |
| Fencing tokens | stale leader's write rejected | fencing belongs at the storage |

## 12. Exam-ready statements

- CAP is about behaviour *during a partition*; P is not a choice.
- `R + W > N` guarantees overlap, not linearizability.
- Exactly-once delivery across a network is a myth; idempotency makes at-least-once safe.
- A lock without a fencing token does not prevent split-brain writes.
- Eventual consistency is a product decision, not only a technical one.
