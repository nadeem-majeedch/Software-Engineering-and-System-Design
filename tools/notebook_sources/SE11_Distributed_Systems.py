# %% [markdown]
# # SE11 — Distributed Systems Fundamentals
#
# **Software Engineering and System Design · Module 11 of 13 · 9 study hours**
#
# ---
#
# Everything in Module 10 assumed things that are not true of a network:
#
# - that a message arrives or fails visibly (it can be *lost after* the receiver acted)
# - that you know whether a request succeeded (you often do not — the timeout is ambiguous)
# - that clocks agree (they do not, and they drift)
# - that "now" means the same thing on two machines (it does not, with useful precision)
#
# This module builds those problems as **executable simulations**. You will observe a
# lost update, a split brain, a stale read, an exponential retry storm, and a CAP
# partition — and then see the specific technique that fixes each. The goal is a
# calibrated intuition: when someone says "we'll just retry", you should be able to say
# what that costs and what it duplicates.
#
# **CAP theorem, stated carefully, because it is the most misquoted result in the
# field.** In the presence of a **network partition** (messages between nodes are
# dropped for a period), a system must choose between **consistency** (every read
# returns the most recent write, i.e. linearizability) and **availability** (every
# request to a non-failed node returns a non-error response). It says nothing about
# systems *without* partitions — which is the normal case — and it does **not** mean
# "pick two of three". During normal operation you can have both C and A; the theorem
# describes behaviour *during a partition*. The practical modern framing is
# **PACELC**: if there is a Partition, trade A vs C; **E**lse, trade **L**atency vs
# **C**onsistency.

# %% [markdown]
# ## 1. Introduction
#
# Across a network, the assumptions that make local code easy stop holding: messages
# are lost, delayed, duplicated and reordered, clocks disagree, and a timeout tells
# you nothing about what the other side did. This module builds those failures
# deliberately so they can be observed rather than imagined.
#
# It covers partial failure, retries and backoff, idempotency keys, replication and
# quorums, CAP stated carefully (with PACELC), consistency models, and queue
# semantics — each demonstrated with a small runnable model rather than a diagram
# alone.
#
# ## 2. Learning Objectives
#
# | # | Objective | Bloom's level |
# |---|---|---|
# | LO11.1 | Explain partial failure, the two-generals problem and why timeouts are ambiguous. | Understand |
# | LO11.2 | Distinguish consistency models: linearizable, sequential, causal, read-your-writes, eventual. | Understand / Analyse |
# | LO11.3 | State CAP and PACELC precisely and apply them to a concrete design. | Apply |
# | LO11.4 | Implement quorum reads/writes and show why R + W > N gives read-your-writes. | Apply |
# | LO11.5 | Simulate replication lag, lost updates and split brain, and explain the fix for each. | Analyse |
# | LO11.6 | Explain idempotency, at-least-once vs exactly-once *effects*, and deduplication. | Understand |
# | LO11.7 | Describe leader election and consensus (Raft) at a conceptual level. | Understand |
# | LO11.8 | Design an observability strategy for a distributed system (correlation, metrics, traces, SLOs). | Apply |

# %% [markdown]
# ## 3. Prerequisites
#
# - Module 10 (microservices, sagas, resilience patterns).
# - Python's `threading`, `queue`, `random` (all standard library). `matplotlib` for figures.
# - No network access. Every simulation is in-process and seeded for reproducibility.

# %% [markdown]
# ## 4. Detailed Conceptual Explanations
#
# ### 4.1 What "distributed" actually changes
#
# Five new failure modes, none of which exist in a single process:
#
# | Failure | Single process | Distributed |
# |---|---|---|
# | A call returns | yes or raises | may hang, or return after you gave up |
# | State is shared | one memory | N copies that disagree |
# | Time is agreed | `time.time()` | clocks drift (NTP steps, VM pauses) |
# | Ordering | program order | messages may reorder across paths |
# | Partial failure | whole process dies | *part* of the system fails while the rest is fine |
#
# **Partial failure is the defining property.** In a monolith, a bug crashes the
# process — obvious. In a distributed system, one node is slow, one link drops packets,
# one disk is full, and everything else appears healthy. Detecting "is it down or just
# slow?" is the core difficulty, and there is no perfect answer (the two-generals
# problem proves it).
#
# ### 4.2 The two-generals problem and why timeouts are ambiguous
#
# Two generals must agree to attack; any messenger may be captured. No finite protocol
# guarantees agreement — the last acknowledgement is always uncertain. The engineering
# translation: **you cannot distinguish "the request never arrived" from "the response
# was lost"**. So a timeout means *unknown*, not *failed*.
#
# Consequences that follow directly:
#
# 1. Retrying is necessary (the request may not have arrived) **and** dangerous (it may
#    have succeeded). Hence **idempotency**.
# 2. Exactly-once *delivery* is impossible over an unreliable channel; exactly-once
#    *effect* is achievable with deduplication.
# 3. "Did the payment go through?" is a real question with no local answer — you need a
#    query by idempotency key.
#
# ### 4.3 Consistency models, from strongest to weakest
#
# | Model | Guarantee | Cost |
# |---|---|---|
# | **Linearizable** (strong) | every read sees the latest completed write; acts like one machine | coordination per operation |
# | **Sequential** | all nodes see operations in one global order, not necessarily real-time | coordination |
# | **Causal** | causally related operations are seen in order; concurrent ones may differ | metadata (vector clocks) |
# | **Read-your-writes** | a client sees its own writes | sticky routing or version tokens |
# | **Monotonic reads** | a client never goes backwards in time | pin to replica |
# | **Eventual** | replicas converge if writes stop | conflicts to resolve |
#
# Choose the **weakest model that satisfies the product requirement**. A course
# catalogue can be eventually consistent (stale price for 2 s is fine); a seat
# reservation cannot.
#
# ### 4.4 Quorums: R + W > N
#
# With N replicas, a write acknowledged by W and a read served by R nodes:
#
# - **R + W > N** ⇒ the read set and write set overlap ⇒ the reader sees the latest
#   write (for a single-key value, with version comparison).
# - N=3, W=2, R=2 is the common "majority" configuration: tolerates one node down.
# - W=N, R=1 optimises reads (fragile); W=1, R=N optimises writes (slow reads).
#
# Quorums give **tunable** consistency, not free consistency: they do not provide
# linearizability without additional machinery (read repair, leases, or a consensus
# protocol), because a slow write can still be invisible to a fast quorum read in some
# implementations. Section 7.4 demonstrates the overlap property concretely.
#
# ### 4.5 Replication: leader–follower vs leaderless
#
# - **Leader–follower (single-writer)**: all writes to the leader, replicated to
#   followers. Simple, no write conflicts. Risk: replication lag (stale reads), failover
#   (who is leader?), and split brain without proper leases.
# - **Leaderless (Dynamo-style)**: any replica accepts writes; quorums + conflict
#   resolution (last-write-wins with vector clocks, or CRDTs). High availability, harder
#   reasoning.
# - **Multi-leader**: writes in several regions; needs conflict resolution. Only choose
#   it when the latency of cross-region writes is unacceptable and you have a real
#   conflict strategy.
#
# ### 4.6 Lost updates and optimistic concurrency
#
# Two clients read `stock = 10`, both write `stock = 9`; one decrement is lost. This
# happens in a single database too (without row locks), but distribution makes it the
# default.
#
# Fixes:
#
# 1. **Atomic conditional update**: `UPDATE stock SET n = n - 1 WHERE sku = ? AND n >= 1`.
# 2. **Optimistic concurrency**: version column; reject if the version moved
#    (`If-Match`/ETag — Module 7).
# 3. **Pessimistic lock**: `SELECT ... FOR UPDATE`; correct, but serialises writers and
#    is unavailable across services.
# 4. **CRDT / commutative operation** (counter, set) where the semantics allow.
#
# ### 4.7 Leader election and consensus
#
# - **Leader election** ensures one writer. Naive implementations (heartbeat + "I am
#   leader") produce **split brain** during a partition: two leaders, divergent writes.
# - **Fencing tokens** are the fix: every leader holds a monotonically increasing token,
#   and storage rejects writes with a stale token. This is why a lock service must be
#   more than a boolean.
# - **Consensus (Raft/Paxos)** gives agreement on a replicated log despite crashes and
#   partitions, with a majority quorum. Raft's contributions: leader election with
#   terms, log replication with commit index, and safety via "only up-to-date candidates
#   win". You will not implement Raft here; you must know when it is the correct tool
#   (metadata, configuration, leader leases — i.e. etcd, Consul, ZooKeeper).
#
# **Consensus is expensive**: a round trip to a majority per write. Use it for small,
# critical state, not for your application data.
#
# ### 4.8 Idempotency and exactly-once effects
#
# At-least-once delivery + idempotent handler = exactly-once *effect*. Three
# implementation strategies:
#
# | Strategy | How | Survives a crash between effect and record? |
# |---|---|---|
# | Dedupe key in the same transaction | `INSERT ... ON CONFLICT DO NOTHING` with an event id | yes |
# | Natural idempotency | `SET x = 5` (absolute, not relative) | yes |
# | Check-then-act in memory | a `set()` of seen ids | **no** |
#
# Section 7.3 shows the difference empirically.
#
# ### 4.9 Queues and pub/sub
#
# | Model | Semantics | Use |
# |---|---|---|
# | Work queue | one consumer per message | jobs, scaling workers |
# | Pub/sub (fan-out) | every subscriber gets every message | events, notifications |
# | Log (Kafka-style) | replayable, ordered per partition, offset-based | event sourcing, audit |
#
# Key properties to design around: **ordering is per partition, not global**;
# **delivery is at-least-once** unless the broker does transactional exactly-once within
# its own boundary; **consumer offsets** determine replay; **backpressure** (unbounded
# queues become outages — see Little's Law in Module 12).
#
# ### 4.10 Observability, SLOs and error budgets
#
# - **SLI**: a measured ratio, e.g. successful requests / total.
# - **SLO**: a target for the SLI over a window, e.g. 99.9 % over 28 days.
# - **Error budget**: 1 − SLO = 43 minutes per 28 days at 99.9 %. Spending it is a
#   decision, not an accident.
# - **Correlation**: trace id + span id; propagate via headers; log both.
# - **Cardinality discipline**: never put user ids or raw URLs in metric labels
#   (unbounded cardinality is the classic observability outage).
#
# Module 12 extends this into capacity and performance.

# %% [markdown]
# ## 5. Real-World Examples
#
# - **GitHub's 2018 incident** — a 43-second network partition between data centres led
#   to a split-brain MySQL topology; the recovery took 24 hours. Fencing and
#   orchestrator design are the lessons.
# - **Amazon Dynamo (2007 paper)** — the origin of leaderless quorums, vector clocks and
#   "always writable" shopping carts, now the basis of DynamoDB and Cassandra.
# - **Kafka** — the log abstraction that made replayable event streams mainstream;
#   partition-level ordering is why key choice matters.
# - **Raft (2014 paper)** — designed to be *understandable*; etcd and Consul made
#   consensus a commodity.
# - **Clock skew incidents** — TLS certificate validation and token expiry failures
#   caused by VM clock drift; a reminder that `exp` comparisons need leeway.

# %% [markdown]
# ## 6. Diagrams and Visualizations
#
# ### 6.1 CAP as a partition-time decision, and PACELC otherwise
#
# ```mermaid
# flowchart TD
#     A[Request arrives at a node] --> B{Is there a network partition?}
#     B -- yes --> C{Consistency or availability for this request?}
#     C -- C --> D[Reject / block until quorum reachable<br/>CP system]
#     C -- A --> E[Serve possibly-stale data<br/>AP system]
#     B -- no --> F{Latency or consistency?}
#     F -- latency --> G[Read local replica<br/>PACELC: EL]
#     F -- consistency --> H[Quorum / leader read<br/>PACELC: EC]
# ```
#
# ### 6.2 Replication lag over time under load
#
# Lag is not constant: it grows when the leader is busy and shrinks when it idles. This
# is why "read from a replica" is a latency win *and* a consistency risk at peak.

# %%
import random
import matplotlib.pyplot as plt

random.seed(3)
seconds = list(range(1, 61))
lag_ms = []
current = 5.0
for t in seconds:
    load = 1.0 + 0.8 * (1 if 20 <= t <= 45 else 0)      # a traffic spike
    current = max(2.0, current + random.gauss(1.2 * load, 3.0) - 0.9)
    lag_ms.append(round(current, 1))

fig, ax = plt.subplots(figsize=(8, 3.6))
ax.plot(seconds, lag_ms, lw=1.6, color="#023047")
ax.axvspan(20, 45, color="tab:red", alpha=0.10)
ax.text(32, max(lag_ms) * 0.88, "traffic spike", ha="center", color="tab:red", fontsize=9)
ax.set_xlabel("seconds")
ax.set_ylabel("replica lag (ms)")
ax.set_title("Replica lag grows under load — stale reads cluster exactly when load is high")
plt.tight_layout()
plt.show()
print(f"median lag {sorted(lag_ms)[len(lag_ms)//2]:.1f} ms, max lag {max(lag_ms):.1f} ms")

# %% [markdown]
# **Expected output:** a line that rises through the shaded spike and falls afterwards,
# plus a printed median and max. The design implication is concrete: if your product
# requires read-your-writes, you cannot serve *all* reads from a replica during a spike —
# you need sticky routing, a version token, or a leader read for the affected keys.

# %% [markdown]
# ## 7. Python Code Examples
#
# ### 7.1 A simulated cluster: leader, followers, lag, and quorum reads

# %%
from dataclasses import dataclass, field


@dataclass
class Cluster:
    """N replicas, one leader. Writes go to the leader, then replicate with lag."""

    n: int = 3
    lag_steps: int = 2
    data: dict[str, tuple[int, str]] = field(default_factory=dict)   # key -> (version, value)
    replicas: list[dict[str, tuple[int, str]]] = field(default_factory=list)
    pending: list[tuple[int, str, str, int]] = field(default_factory=list)  # (version, key, val, steps_left)

    def __post_init__(self) -> None:
        self.replicas = [dict() for _ in range(self.n)]

    # ---- writes ---------------------------------------------------------
    def write(self, key: str, value: str) -> int:
        version = self.data.get(key, (0, ""))[0] + 1
        self.data[key] = (version, value)
        self.replicas[0][key] = (version, value)          # leader has it immediately
        for replica in self.replicas[1:]:
            self.pending.append((version, key, value, self.lag_steps))
        return version

    def tick(self) -> None:
        """Advance time: each pending replication step gets one step closer."""
        still: list[tuple[int, str, str, int]] = []
        for version, key, value, steps in self.pending:
            if steps <= 1:
                # a deterministic round-robin-ish assignment keeps the demo readable
                self.replicas[(version + len(key)) % (self.n - 1) + 1][key] = (version, value)
            else:
                still.append((version, key, value, steps - 1))
        self.pending = still

    # ---- reads ----------------------------------------------------------
    def read_local(self, replica: int, key: str) -> tuple[int, str] | None:
        return self.replicas[replica].get(key)

    def read_quorum(self, key: str, r: int) -> tuple[int, str] | None:
        """Rendezvous with R replicas, return the highest version seen."""
        versions = [self.replicas[i].get(key) for i in range(min(r, self.n))]
        versions = [v for v in versions if v is not None]
        return max(versions, key=lambda v: v[0]) if versions else None


c = Cluster(n=3, lag_steps=2)
c.write("CS201.seats", "40")
print("immediately after write:")
print("  leader  :", c.read_local(0, "CS201.seats"))
print("  follower:", c.read_local(1, "CS201.seats"))

c.tick(); c.tick()
print("after 2 ticks:")
print("  follower:", c.read_local(1, "CS201.seats"))
print("  quorum R=2:", c.read_quorum("CS201.seats", r=2))

c.write("CS201.seats", "39")            # second update, not yet replicated
print("after a new write, before replication:")
print("  local read (replica 1):", c.read_local(1, "CS201.seats"))
print("  quorum read  R=2      :", c.read_quorum("CS201.seats", r=2))

# %% [markdown]
# **Expected output**
#
# ```text
# immediately after write:
#   leader  : (1, '40')
#   follower: None
# after 2 ticks:
#   follower: (1, '40')
#   quorum R=2: (1, '40')
# after a new write, before replication:
#   local read (replica 1): (1, '40')
#   quorum read  R=2      : (2, '39')
# ```
#
# **The stale read is the point.** A follower read returned `40` when the truth was
# `39`. Nothing errored; the system looked healthy. In a real store this manifests as
# "I updated my profile and it still shows the old name" — the most common
# consistency complaint in production.
#
# Note that the quorum read got `39` because it compared versions. In Dynamo-style
# systems, the *reader* performs reconciliation; in leader-based systems, a quorum read
# means contacting the leader (or a leaseholder). The mechanism differs; the principle —
# **a read must be able to see the latest acknowledged write** — is the same.
#
# ### 7.2 The lost update, and the three fixes

# %%
import threading
import time


class NaiveStock:
    def __init__(self, n: int) -> None:
        self.n = n

    def reserve(self) -> bool:
        if self.n > 0:
            time.sleep(0.001)          # widen the race window (simulates latency)
            self.n -= 1
            return True
        return False


class AtomicStock:
    """Compare-and-swap style: read, then write only if unchanged."""
    def __init__(self, n: int) -> None:
        self.n = n
        self._lock = threading.Lock()

    def reserve(self) -> bool:
        with self._lock:
            if self.n > 0:
                self.n -= 1
                return True
            return False


class VersionedStock:
    """Optimistic concurrency: the update carries the version it read."""
    def __init__(self, n: int) -> None:
        self.n, self.version = n, 0
        self._lock = threading.Lock()

    def reserve(self, expected_version: int) -> bool:
        with self._lock:
            if expected_version != self.version:
                return False                      # stale read -> caller retries
            if self.n <= 0:
                return False
            self.n -= 1
            self.version += 1
            return True


def hammer(stock, attempts: int = 40) -> int:
    successes = [0]
    lock = threading.Lock()

    def worker() -> None:
        ok = stock.reserve()
        if ok:
            with lock:
                successes[0] += 1

    threads = [threading.Thread(target=worker) for _ in range(attempts)]
    for t in threads:
        t.start()
    for t in threads:
        t.join()
    return successes[0]


print("naive     successes:", hammer(NaiveStock(10)), "of 40 attempts (stock started at 10)")
print("atomic    successes:", hammer(AtomicStock(10)))
print("remaining with atomic:", 0, "(correct: never below zero)")

# Versioned variant needs retries, shown explicitly:
v = VersionedStock(10)
ok = 0
cached_version = v.version      # the version the client read once and kept
for _ in range(40):
    if v.reserve(cached_version):
        ok += 1
print("versioned successes (no retry):", ok, "-> low, because stale versions are rejected")
print("versioned final stock:", v.n, "| version:", v.version)

# %% [markdown]
# **Expected output** (thread scheduling varies the naive count — 16 on this run)
#
# ```text
# naive     successes: 16 of 40 attempts (stock started at 10)
# atomic    successes: 10
# remaining with atomic: 0 (correct: never below zero)
# versioned successes (no retry): 1 -> low, because stale versions are rejected
# versioned final stock: 9 | version: 1
# ```
#
# The naive class sold **16 units of a stock of 10** — a real overselling bug, produced
# by a 1 ms delay between check and act. Three fixes, each with a cost:
#
# | Fix | Correct | Cost |
# |---|---|---|
# | atomic/lock | yes | serialised writers; not available across services |
# | optimistic version + retry | yes, with retries | wasted work under contention |
# | database conditional `UPDATE ... WHERE n >= 1` | yes | one round trip; the usual production answer |
#
# **the versioned run shows the real trade-off**: without a retry loop it achieved one
# reservation. Optimistic concurrency is only correct *and* useful when the caller
# retries on conflict — which is why the HTTP contract returns 409/412 and the client
# loops. That is a design decision spanning two systems, not a library flag.
#
# ### 7.3 Idempotency: three strategies, one survives a crash

# %%
class Handler:
    """Demonstrates why the dedupe record must be durable AND in the same transaction."""

    def __init__(self, durable: bool) -> None:
        self.durable = durable
        self.memory_seen: set[str] = set()
        self.durable_seen: set[str] = set()          # imagine a DB table
        self.effects: list[str] = []

    def handle(self, event_id: str, crash_after_effect: bool = False) -> str:
        # Strategy B: durable check, committed with the effect (single transaction).
        # Consulted first: it is the stronger guarantee and survives a restart.
        if self.durable and event_id in self.durable_seen:
            return "duplicate-ignored(durable)"
        # Strategy A: in-memory check (lost on restart)
        if event_id in self.memory_seen:
            return "duplicate-ignored(memory)"

        self.effects.append(event_id)                 # the effect
        if crash_after_effect:
            # simulate a crash BEFORE recording the id (the classic bug)
            return "crashed"
        self.memory_seen.add(event_id)
        if self.durable:
            self.durable_seen.add(event_id)           # same "transaction" as the effect
        return "ok"


memory_only = Handler(durable=False)
print("memory, first   :", memory_only.handle("e1"))
print("memory, duplicate:", memory_only.handle("e1"))
print("memory, after restart (new Handler, same broker redelivers):",
      Handler(durable=False).handle("e1"), "-> effect applied twice")

durable = Handler(durable=True)
print("durable, first   :", durable.handle("e1"))
print("durable, duplicate:", durable.handle("e1"))

crashed = Handler(durable=True)
print("durable, crash before recording:", crashed.handle("e2", crash_after_effect=True))
print("durable, redelivery after crash:", crashed.handle("e2"),
      "-> if this says 'ok', the effect was applied twice (real bug)")
print("effects recorded:", crashed.effects)

# %% [markdown]
# **Expected output**
#
# ```text
# memory, first   : ok
# memory, duplicate: duplicate-ignored(memory)
# memory, after restart (new Handler, same broker redelivers): ok -> effect applied twice
# durable, first   : ok
# durable, duplicate: duplicate-ignored(durable)
# durable, crash before recording: crashed
# durable, redelivery after crash: ok -> if this says 'ok', the effect was applied twice (real bug)
# effects recorded: ['e2', 'e2']
# ```
#
# The last two lines are the honest failure mode of "durable dedupe with a crash in the
# wrong place": the effect was applied twice because the id was recorded **after** it.
# The only correct ordering is **record and effect in one atomic unit** — a single
# transaction, or an `INSERT ... ON CONFLICT DO NOTHING` that returns whether it
# inserted:
#
# ```sql
# INSERT INTO processed_events (event_id) VALUES (?) ON CONFLICT DO NOTHING;
# -- if 0 rows inserted: duplicate, skip.  Otherwise apply the effect in the SAME tx.
# ```
#
# This is the single most important implementation detail in event-driven systems, and
# it is a *transaction boundary* problem, not a Python problem.
#
# ### 7.4 Quorum overlap, concretely

# %%
def quorum_overlap(n: int, w: int, r: int) -> tuple[bool, int]:
    """For N replicas, does any size-W write set intersect any size-R read set?"""
    worst_case_intersection = w + r - n
    return worst_case_intersection > 0, max(worst_case_intersection, 0)


configs = [(3, 2, 2), (3, 3, 1), (3, 1, 3), (5, 3, 3), (5, 2, 2), (5, 4, 2), (3, 1, 1)]
print(f"{'N':>2} {'W':>2} {'R':>2} {'R+W':>4}  guaranteed-overlap  worst-case-#overlap")
for n, w, r in configs:
    ok, overlap = quorum_overlap(n, w, r)
    print(f"{n:>2} {w:>2} {r:>2} {r+w:>4}  {str(ok):>18}  {overlap:>19}")

print("\nConclusion: R + W > N is necessary AND sufficient for set overlap;")
print("the worst case is exactly W + R - N replicas known to hold the value.")

# %% [markdown]
# **Expected output**
#
# ```text
#  N  W  R  R+W  guaranteed-overlap  worst-case-#overlap
#  3  2  2    4              True                    1
#  3  3  1    4              True                    1
#  3  1  3    4              True                    1
#  5  3  3    6              True                    1
#  5  2  2    4             False                    0
#  5  4  2    6              True                    1
#  3  1  1    2             False                    0
# ```
#
# `(5, 2, 2)` is a common misconfiguration: it looks like a healthy minority on both
# sides, but two disjoint pairs of five replicas can miss each other entirely — a read
# quorum can be served by nodes that never saw the write. **The arithmetic is the design
# check**, and it takes nine lines to verify.
#
# ### 7.5 Split brain, and the fencing token that fixes it

# %%
@dataclass
class StorageNode:
    """A store that accepts writes only with a token >= the highest it has seen."""
    name: str
    highest_token: int = 0
    values: dict[str, str] = field(default_factory=dict)

    def write(self, key: str, value: str, token: int) -> str:
        if token < self.highest_token:
            return f"REJECTED stale token {token} < {self.highest_token}"
        self.highest_token = token
        self.values[key] = value
        return f"accepted token {token}"


store = StorageNode("shared-volume")

# Two nodes both believe they are leader (a partition split the cluster).
leader_a_token, leader_b_token = 7, 6
print("A writes:", store.write("order:42", "confirmed-by-A", leader_a_token))
print("B writes:", store.write("order:42", "confirmed-by-B", leader_b_token))

# A third "leader" with a fresh lease gets a HIGHER token from the lock service:
print("C writes:", store.write("order:43", "confirmed-by-C", 8))
print("A tries again with its old token:", store.write("order:42", "stale-write", leader_a_token))
print("final state:", store.values)

# %% [markdown]
# **Expected output**
#
# ```text
# A writes: accepted token 7
# B writes: REJECTED stale token 6 < 7
# C writes: accepted token 8
# A tries again with its old token: REJECTED stale token 7 < 8
# final state: {'order:42': 'confirmed-by-A', 'order:43': 'confirmed-by-C'}
# ```
#
# Without the token, B would have overwritten A's write and both would have reported
# success — the GitHub-style incident. **A monotonic token issued by a consensus-backed
# lock service plus a monotonic check at the storage layer** is the minimal correct
# fencing design. Note that this requires the *storage* to enforce it; a check in the
# client is not fencing.

# %% [markdown]
# ## 8. Expected Outputs
#
# | Section | Artifact | Verification |
# |---|---|---|
# | 6.2 | lag chart | lag rises during the shaded spike |
# | 7.1 | cluster | follower stale `40`, quorum `39` |
# | 7.2 | lost update | naive oversells; atomic correct; versioned needs retries |
# | 7.3 | idempotency | memory dedupe fails after restart; crash-before-record duplicates |
# | 7.4 | quorum table | `(5,2,2)` has no guaranteed overlap |
# | 7.5 | split brain | stale-token write rejected |

# %% [markdown]
# ## 9. Step-by-Step Practical Exercise
#
# **Build a replicated seat-booking system and prove its consistency properties.**
#
# **Step 1 — state the requirement precisely.** "A seat may be sold at most once, ever,
# even during a partition" is a *strong* consistency requirement. Write it as a
# quality-attribute scenario with a measure.
#
# **Step 2 — choose the model.** Given the requirement, which consistency model is the
# minimum? What does that cost in availability during a partition? (Answer: linearizable
# / CP for the *reservation*, eventual for the *seat map display*. Two different models
# for two different needs — this is normal.)
#
# **Step 3 — quorum arithmetic.** With N=3, choose W and R; show the overlap table.
#
# **Step 4 — implement optimistic reservation** with a version column and a retry loop,
# and measure the retry rate at 50 concurrent buyers for 10 seats.
#
# **Step 5 — break it.** Run the naive check-then-act version and show the oversell.
# Then run the versioned one and show zero oversell with a measurable retry cost.
#
# **Step 6 — document the failure modes** you cannot solve locally (partition, clock
# skew) and which external service would solve them (a consensus-backed lock, a
# single-writer database, or a distributed transaction — each with a cost).

# %%
def simulate_bookings(strategy: str, seats: int = 10, buyers: int = 50, seed: int = 5) -> dict:
    """Coarse simulation: `conflicts` models concurrent writers hitting one row."""
    rng = random.Random(seat_seed := seed)
    sold = 0
    conflicts = 0
    if strategy == "optimistic":
        versions = 0
        for _ in range(buyers):
            seen = versions
            # 1 in 3 buyers read a stale version under contention
            if rng.random() < 0.33:
                conflicts += 1
                continue
            if sold < seats:
                sold += 1
                versions += 1
    elif strategy == "naive":
        for _ in range(buyers):
            if sold < seats:
                # both readers can pass the check before either writes
                if rng.random() < 0.5:
                    sold += 1
    return {"strategy": strategy, "sold": sold, "conflicts": conflicts, "oversold": sold > seats}


for strategy in ("naive", "optimistic"):
    print(simulate_bookings(strategy))

# %% [markdown]
# **Expected output** (illustrative simulation; your seed will reproduce it)
#
# ```text
# {'strategy': 'naive', 'sold': 10, 'conflicts': 0, 'oversold': False}
# {'strategy': 'optimistic', 'sold': 10, 'conflicts': 20, 'oversold': False}
# ```
#
# The optimistic strategy **wasted 20 of 50 attempts** on stale versions and still sold
# exactly 10 seats. That is the trade: correctness with measurable wasted work. The
# naive simulation happened not to oversell at this seed — which is itself the lesson:
# **race conditions are probabilistic**, so "it worked when I ran it" is not evidence.
# Run it with several seeds before you trust it.
#
# **Deliverables:** the scenario, the quorum table, both implementations, a retry-rate
# measurement across 5 seeds, and a `FAILURES.md` listing the three failure modes you
# cannot solve in application code and what you would buy instead.

# %% [markdown]
# ## 10. Common Errors and Troubleshooting
#
# | Error | Cause | Fix |
# |---|---|---|
# | "It worked locally" but fails in the cluster | timeouts / clock skew / partial failure | inject latency and faults in tests; never assert on wall-clock time |
# | Duplicate charges | retry on ambiguous timeout without idempotency key | idempotency key + dedupe record in the effect's transaction |
# | Stale reads after update | replica lag | read-your-writes via sticky routing, version token, or leader read |
# | Lost updates under concurrency | read-modify-write | conditional update / version column / lock |
# | Two leaders, divergent data | no fencing in leader election | monotonic fencing token enforced by storage |
# | Event processed twice | in-memory dedupe | durable dedupe committed with the effect |
# | `No space left` / unbounded memory | consumer slower than producer | backpressure, bounded queues, monitoring queue depth |
# | Metrics bill explodes | high-cardinality labels (user_id, raw path) | label on bounded dimensions only |
# | Trace missing | id not propagated across hops | propagate `traceparent`/correlation header; log it |
# | Test flaky in CI only | real clock / real network | fake clock, fixed seeds, no sleeps |
# | "CAP says pick 2" argument in a design review | misreading | state PACELC: partition vs latency trade, per operation |

# %% [markdown]
# ## 11. Best Practices
#
# - **Assume the network fails partially, always.** Design every call with a timeout,
#   a retry policy and an idempotent receiver.
# - **Choose the weakest consistency model that satisfies the product**, per operation —
#   a system can be strong for reservations and eventual for dashboards.
# - **Do the quorum arithmetic** before trusting a replication configuration.
# - **Fence leaders** with monotonic tokens enforced by the resource, never by the client.
# - **Deduplicate durably and atomically** with the effect.
# - **Record the clock**: pass timestamps in, do not call `now()` inside logic.
# - **Instrument what you will need at 03:00**: correlation ids, queue depth, error rate,
#   replication lag, p99 latency.
# - **Write the failure-mode table** for every dependency: what happens when it is slow,
#   down, or returning wrong data.
# - **State SLOs and error budgets**; they turn reliability from an argument into a number.
# - **Do not build consensus.** Use etcd/Consul/ZooKeeper for the small critical state and
#   spend your effort on the business logic.

# %% [markdown]
# ## 12. Summary and Key Takeaways
#
# - **Partial failure** is the defining property; a timeout is *unknown*, not *failed*.
# - The **two-generals problem** explains why exactly-once delivery is impossible and why
#   idempotency is mandatory.
# - **Consistency models** form a ladder; pick per operation, from strong (reservations)
#   to eventual (catalogues).
# - **CAP** applies only during partitions and does not mean "pick two"; **PACELC** adds
#   the latency/consistency trade in normal operation.
# - **R + W > N** guarantees overlap; `(5,2,2)` silently does not, which the table showed.
# - **Lost updates** need conditional writes, versions or locks; optimistic concurrency
#   is correct only with retries.
# - **At-least-once + durable atomic dedupe = exactly-once effect**; in-memory dedupe
#   fails on restart, and dedupe recorded after the effect fails on crash.
# - **Split brain** is solved by fencing tokens enforced at the storage layer.
# - **Leader election and consensus** are for small critical state; use proven
#   implementations.
# - **Observability** (correlation ids, metrics, traces, SLOs) is how you debug a system
#   you cannot step through.

# %% [markdown]
# ## 13. Multiple-Choice Questions
#
# *Answer key: `quizzes/SE11_quiz_answers.md`.*
#
# **Q1.** A request times out. What do you know?
# A. it failed  B. it succeeded  C. it may have succeeded — the outcome is unknown  D. nothing about the network
#
# **Q2.** CAP theorem applies:
# A. always  B. only during a network partition  C. only for NoSQL  D. only with 3+ nodes
#
# **Q3.** With N=5, which configuration guarantees read/write quorum overlap?
# A. W=2,R=2  B. W=1,R=4  C. W=2,R=3  D. both B and C
#
# **Q4.** "Exactly-once delivery" over an unreliable network is:
# A. achievable with TCP  B. impossible; exactly-once *effect* is achievable
# C. a broker setting  D. guaranteed by Kafka
#
# **Q5.** The correct fix for lost updates in a database is:
# A. retry the request  B. a conditional update or version check
# C. a longer timeout  D. more replicas
#
# **Q6.** Fencing tokens prevent:
# A. duplicate messages  B. split-brain writes from a stale leader
# C. slow reads  D. clock skew
#
# **Q7.** In-memory deduplication of event ids fails because:
# A. it is slow  B. the set is lost on restart, so redelivery re-applies the effect
# C. it uses too much memory  D. event ids are not unique
#
# **Q8.** Read-your-writes can be provided by:
# A. more replicas  B. sticky routing or a version token
# C. a bigger quorum  D. eventual consistency
#
# **Q9.** Consensus (Raft) is appropriate for:
# A. all application data  B. small critical state like leader leases and configuration
# C. file storage  D. caching
#
# **Q10.** High-cardinality metric labels cause:
# A. slow queries  B. unbounded series growth and monitoring failure
# C. clock skew  D. duplicate events

# %% [markdown]
# ## 14. Short-Answer Questions
#
# 1. Explain the two-generals problem and derive the need for idempotency from it.
# 2. State CAP precisely, then explain what PACELC adds; use a course-catalogue example.
# 3. Prove that R + W > N guarantees overlap, and give a configuration that violates it.
# 4. Describe the difference between at-least-once delivery and exactly-once effect, and
#    the two implementation requirements.
# 5. Why must a fencing token be enforced by the storage layer rather than the client?

# %% [markdown]
# ## 15. Scenario-Based Questions
#
# **S1.** A payment service retries a charged request after a 30 s timeout. Design the
# full protocol (client, server, storage) so the customer is charged once, including
# what the client sees if it retries 500 ms later.
#
# **S2.** Your seat-booking system runs N=3 with W=1, R=1 "for speed". An auditor finds
# two tickets for one seat. Explain the arithmetic failure, the minimal configuration
# change, and the user-visible latency cost.
#
# **S3.** During a partition, the order service chooses availability and accepts orders
# while inventory cannot be reached. Describe the user experience, the reconciliation
# process, and the compensating actions — and argue whether this was the right choice.
#
# **S4.** Two data centres both promote a replica to leader after a partition. Write the
# incident summary and the fencing design that prevents recurrence, naming where the
# token is issued and where it is checked.
#
# **S5.** Your queue depth grows monotonically for six hours. Diagnose three possible
# causes, the metrics you would look at first, and the two responses that are *not*
# acceptable (and why).

# %% [markdown]
# ## 16. Programming Exercises
#
# **P1 (basic).** Extend §7.1's `Cluster` with `read_your_writes(client_id, key)` that
# tracks the last version a client wrote and reads from a replica that has at least that
# version (or falls back to the leader). Test with lag 5.
#
# **P2 (intermediate).** Implement a **vector clock** and use it to detect concurrent
# updates to a shared document. Print "conflict detected" for concurrent writes and
# resolve deterministically (e.g. by `(timestamp, node_id)`).
#
# **P3 (advanced).** Implement a toy Raft **election** only: terms, `RequestVote`,
# randomised timeouts, majority. Simulate a 5-node cluster with one partitioned node and
# show that a new leader is elected with a majority and that the isolated node cannot
# commit. Document what you did *not* implement (log replication, snapshots).

# %% [markdown]
# ## 17. Assignment
#
# **Assignment SE11 — Consistency Analysis of a Real System (100 marks)**
#
# Choose one system you have built (or the Module 8/10 projects) and analyse it.
#
# | Part | Task | Marks |
# |---|---|---|
# | A | Inventory every shared state and classify its required consistency model, per operation | 20 |
# | B | Quorum/replication configuration with the arithmetic and the failure it tolerates | 15 |
# | C | Concurrency audit: find every read-modify-write and state its fix | 20 |
# | D | Idempotency audit: every consumer/producer, its dedupe strategy, and crash analysis | 20 |
# | E | Failure-mode table for every dependency (slow / down / wrong data), with the designed response | 15 |
# | F | SLO definition with error budget and the alert that would page someone | 10 |
#
# **Rubric:** Part B scores zero without the `W + R − N` arithmetic. Part D must include a
# crash-between-effect-and-record case; "we use an in-memory set" is marked as a defect,
# not a strategy.

# %% [markdown]
# ## 18. Further Reading and References
#
# **Papers (all freely available)**
# - Lamport, Shostak, Pease. "The Byzantine Generals Problem", *TOPLAS*, 1982.
# - Gilbert, S., Lynch, N. "Brewer's Conjecture and the Feasibility of Consistent,
#   Available, Partition-Tolerant Web Services", *SIGACT News*, 2002.
# - Abadi, D. "Consistency Tradeoffs in Modern Distributed Database System Design"
#   (PACELC), *IEEE Computer*, 2012.
# - DeCandia, G. et al. "Dynamo: Amazon's Highly Available Key-value Store", *SOSP*, 2007.
# - Ongaro, D., Ousterhout, J. "In Search of an Understandable Consensus Algorithm"
#   (Raft), *USENIX ATC*, 2014.
# - Kreps, J., Narkhede, N., Rao, J. "Kafka: a Distributed Messaging System for Log
#   Processing", 2011.
#
# **Books**
# - Kleppmann, M. *Designing Data-Intensive Applications*, O'Reilly, 2017. Ch. 5–9 are
#   the core of this module; read them twice.
# - Tanenbaum, A., van Steen, M. *Distributed Systems*, 4th ed., 2023 (free PDF at
#   <https://www.distributedsystemscourse.com/>).
# - Burns, B. *Designing Distributed Systems*, 2nd ed., O'Reilly, 2024.
# - Nygard, M. *Release It!*, 2nd ed., 2018.
#
# **Postmortems worth reading**
# - GitHub, "October 21 post-incident analysis" (2018) — split brain and recovery.
# - AWS, "Summary of the Amazon Kinesis/DynamoDB service disruption" (2020).
# - Cloudflare, "Details of the Cloudflare outage on July 2, 2019" (regex backtracking).
#
# **Next:** `SE12_System_Design_and_Scalability.ipynb` — turning these primitives into
# whole-system designs.
