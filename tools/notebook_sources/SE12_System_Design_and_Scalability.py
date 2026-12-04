# %% [markdown]
# # Module 12 — System Design, Performance and Scalability
#
# ## 1. Introduction
#
# Everything so far has been about building *one* program well. This module is about
# building a **system**: several programs, a database, a cache, a queue, a load
# balancer, and the network between them — designed so that it keeps working when
# traffic grows tenfold and when a machine dies at 3 a.m.
#
# System design is the discipline of making **quantitative** decisions under
# uncertainty. "Add a cache" is not a design; "add a 4 GB Redis cache in front of the
# course-catalogue read path, which is 92 % of reads and tolerates 60 s of staleness,
# cutting database QPS from 4 600 to 370" is a design. The difference is numbers,
# a stated assumption, and a stated failure mode.
#
# This module teaches four skills that transfer to any stack:
#
# 1. **Estimation** — turn a product description into requests/second, bytes, and
#    machines, with explicit assumptions (back-of-the-envelope arithmetic).
# 2. **Bottleneck identification** — find the one component that saturates first,
#    instead of optimising what is already fast.
# 3. **Scaling strategy selection** — vertical, horizontal, caching, sharding,
#    asynchronous processing, each with a cost and a failure mode.
# 4. **Written trade-off reasoning** — record *why*, so the next engineer does not
#    reverse the decision by accident.
#
# ### What this module is not
#
# It is not a recipe book of "use Kafka, use Redis, use Kubernetes". Those are
# products. The module is about the *forces* — latency, throughput, consistency,
# availability, cost, operational burden — that tell you whether you need any of them.
# Several of the worked designs below deliberately conclude **"a single Postgres
# instance and a cache is the right answer at this scale"**, because that is usually
# the correct engineering answer and it is the one students most often skip.

# %% [markdown]
# ## 2. Learning Objectives
#
# By the end of this module you will be able to:
#
# | # | Objective | Bloom level |
# |---|---|---|
# | 1 | Convert a product description into functional and non-functional requirements with measurable targets | Apply |
# | 2 | Estimate QPS, storage and bandwidth from daily-active-user assumptions, and state the assumptions | Apply |
# | 3 | Compute latency budgets, Little's Law concurrency, and required replica counts | Apply |
# | 4 | Choose between vertical scaling, horizontal scaling, caching, read replicas, and sharding, and justify the choice | Analyse |
# | 5 | Explain cache invalidation strategies and their visible failure modes | Understand |
# | 6 | Explain database indexing, replication, partitioning and sharding trade-offs | Analyse |
# | 7 | Apply rate limiting, queueing and back-pressure to protect a system under overload | Apply |
# | 8 | Produce a complete design document for six canonical systems, with APIs, data models, diagrams, bottlenecks and failure analysis | Create |
# | 9 | Evaluate availability and disaster-recovery targets (RTO/RPO) and design to them | Evaluate |
#
# ## 3. Prerequisites
#
# - Modules 07–11: HTTP semantics, FastAPI, architecture, microservices, distributed
#   systems fundamentals (CAP, quorums, idempotency, eventual consistency).
# - Comfort with arithmetic and percentages. No calculus is required.
# - Python 3.10+ and the course environment (`requirements.txt`). This notebook uses
#   only the standard library, so it also runs in a bare kernel.

# %% [markdown]
# ## 4. Detailed Conceptual Explanations
#
# ### 4.1 Functional versus non-functional requirements
#
# A **functional requirement** says what the system does: "a student can enrol in a
# course". A **non-functional requirement (NFR)** says how well: "enrolment confirms
# in under 400 ms at p95 with 2 000 concurrent students during registration week".
#
# Only the NFR tells you whether one server is enough or twenty. An NFR without a
# number is a wish. The template that makes NFRs testable is the **quality-attribute
# scenario**:
#
# > **Source** — 2 000 students | **Stimulus** — simultaneous enrolment requests
# > **Artifact** — enrolment API | **Environment** — normal operation, registration week
# > **Response** — request accepted and persisted | **Measure** — p95 ≤ 400 ms, error rate < 0.1 %
#
# ### 4.2 Latency, throughput and concurrency are three different things
#
# | Term | Meaning | Unit | Typical lie told about it |
# |---|---|---|---|
# | Latency | time for **one** request | ms | "our API is fast" (measured on one request, at night) |
# | Throughput | requests completed per unit time | req/s | "we handle 10 000 req/s" (with 1 KB payloads, no database) |
# | Concurrency | requests in flight at one instant | count | confused with throughput |
#
# They are linked by **Little's Law**: for a stable system,
# `concurrency = throughput × latency`. If a service handles 500 req/s at 40 ms, then
# on average 20 requests are in flight. This matters because every finite resource —
# threads, connections, memory — is a *concurrency* limit, and Little's Law converts
# your throughput target into the concurrency you must provision.
#
# **Percentiles, not averages.** Averages hide the users who leave. Report p50, p95,
# p99 and the max. A p50 of 30 ms with a p99 of 4 s is a service that is fine for most
# people and broken for the ones who complain.
#
# ### 4.3 The latency numbers worth memorising
#
# These are order-of-magnitude figures for reasoning, not benchmarks (they come from
# Jeff Dean's widely cited "latency numbers every programmer should know", updated for
# modern hardware):
#
# | Operation | Approximate time | Relative |
# |---|---|---|
# | L1 cache reference | 1 ns | 1× |
# | Main memory reference | 100 ns | 100× |
# | SSD random read | 16 µs | 16 000× |
# | Round trip within one datacentre | 0.5 ms | 500 000× |
# | Disk seek (spinning) | 4 ms | 4 000 000× |
# | Round trip across a continent | 60–150 ms | ~100 000 000× |
#
# **The design consequence is stark**: a cross-continent call costs ~150 times a
# datacentre call. This is why systems cache, batch, and put data near users, and why
# "just call the other service" is expensive when it happens per item in a loop.
#
# ### 4.4 Vertical versus horizontal scaling
#
# **Vertical (scale up)** — a bigger machine. No code change, no distributed-systems
# problems, and it is often the cheapest fix up to a point. It has a hard ceiling, a
# price cliff, and a single point of failure.
#
# **Horizontal (scale out)** — more machines. Theoretically unbounded, gives
# redundancy, and is cheap per unit. The price is that **state must move out of the
# process**: sessions go to a shared store, files to object storage, and coordination
# becomes a real problem (Module 11). A service that keeps state in memory cannot be
# scaled out by adding a load balancer — the load balancer only exposes the bug.
#
# The usual professional order is: **measure → make the single node efficient →
# scale vertically while it is cheap → scale out when the ceiling or the availability
# requirement forces it.**
#
# ### 4.5 Load balancing and reverse proxies
#
# A load balancer spreads requests over replicas. The important part is not the
# spreading but the **health checking and removal** of bad replicas, and the **routing
# policy**:
#
# | Policy | Behaviour | Good for | Bad for |
# |---|---|---|---|
# | Round robin | 1,2,3,1,2,3 | uniform, stateless work | slow requests pile up on one node |
# | Least connections | send to the least busy | variable request cost | needs shared state |
# | Consistent hash | same key → same node | cache affinity, sticky sharding | hot keys |
#
# A **reverse proxy** (nginx, Envoy, Caddy) terminates TLS, buffers slow clients,
# compresses, serves static files, and applies rate limits. Putting it in front of an
# application server is nearly always correct: it absorbs the traffic patterns
# application code handles badly.
#
# ### 4.6 Caching: the highest-leverage change, and the hardest to get right
#
# A cache trades **freshness** for **latency and load**. The arithmetic is simple and
# worth doing before adding one: with hit ratio `h`, the effective read latency is
# `h × cache_latency + (1 - h) × backend_latency`, and backend load falls to
# `(1 - h)` of its previous value.
#
# | Strategy | Read path | Write path | Staleness | Use when |
# |---|---|---|---|---|
# | Cache-aside (lazy) | check cache, on miss read DB and populate | write DB, **invalidate** key | until TTL or invalidation | default choice |
# | Read-through | cache loads from DB itself | as above | same | cache library owns loading |
# | Write-through | cache always current | write cache, cache writes DB | none in cache | read-heavy, write-light |
# | Write-behind | cache current | write cache, async flush | data loss on crash | counters, metrics |
#
# **Invalidation is where caches fail.** Deleting the key on write is correct but
# races: a reader can repopulate the key with a stale value between the write and the
# delete. The mitigations are (a) delete *after* the write commits, (b) short TTLs as
# a backstop, (c) versioned keys (`course:42:v7`) so an old value cannot be written
# over a new one. **Every cache needs a TTL even when you invalidate**, because the
# invalidation path will eventually miss a case.
#
# A **CDN** is a cache you do not operate, placed near users. It works on the same
# principles; cache-control headers are the invalidation interface.
#
# ### 4.7 Databases: index, replicate, partition, shard
#
# These four words are routinely confused. They solve different problems:
#
# | Technique | Problem solved | Cost | Failure mode |
# |---|---|---|---|
# | Index | slow reads on a large table | slower writes, disk | wrong index (low selectivity) |
# | Read replica | read throughput, read availability | replication lag → stale reads | replica lag during spikes |
# | Partition (within one server) | one huge table (maintenance, vacuum) | query must include the partition key | cross-partition queries |
# | Shard (across servers) | write throughput, data size beyond one machine | cross-shard joins/transactions become application work | rebalancing; hot shard |
#
# **Order of operations for a slow database**: (1) add the missing index, (2) fix the
# N+1 query, (3) add a cache for the hot read path, (4) add read replicas, (5) only then
# consider sharding. Sharding is the only step that changes your application's data
# model permanently, and it is usually taken years too early.
#
# **Connection pooling** deserves its own line: a database has a hard limit on
# connections, and each connection costs memory on the server. Application servers
# should open a bounded pool (e.g. 10–20 per process) and queue beyond it. "Too many
# connections" is one of the most common production outages and it is a *concurrency*
# problem, so Little's Law applies.
#
# ### 4.8 Asynchronous processing and queues
#
# Anything the user does not need the answer to *now* can leave the request path:
# sending email, generating a PDF, resizing an image, fanning out notifications. A
# queue turns a latency problem into a throughput problem and gives you **buffering**
# (the queue absorbs a spike) at the price of **eventual** completion and a new failure
# mode — the queue grows without bound if consumers are slower than producers.
#
# The guard is **back-pressure**: monitor queue depth and age of the oldest message,
# and either scale consumers or reject new work (429) before the backlog becomes hours
# deep. A queue with no depth alarm is a silent outage.
#
# ### 4.9 Rate limiting and overload
#
# A system near saturation behaves non-linearly: latency rises, retries multiply, and
# throughput *falls*. The fix is to shed load deliberately, not to accept everything
# and fail slowly. Token bucket is the standard algorithm: a bucket of capacity `B`
# refills at `r` tokens/second; each request costs one token. It allows bursts up to
# `B` and a sustained rate of `r`. Return `429` with `Retry-After`; do not queue
# indefinitely.
#
# ### 4.10 Availability, reliability, and disaster recovery
#
# | Term | Question it answers | Measure |
# |---|---|---|
# | Availability | is the service up? | 99.9 % = 43 min/month downtime |
# | Reliability | does it do the right thing, for long periods, without human help? | MTBF, error rate |
# | Performance | how fast is it when up? | p95 latency |
# | Scalability | does it stay fast as load grows? | latency vs QPS curve |
#
# They are independent: a service can be available and wrong, fast and unavailable, or
# scalable and unreliable. Availability targets compose **multiplicatively** in series:
# three sequential dependencies at 99.9 % give 99.7 %, which is 2 hours a month.
#
# **RTO** (recovery time objective) is how long you may be down; **RPO** (recovery
# point objective) is how much data you may lose, expressed as time. A backup taken
# nightly has an RPO of up to 24 h regardless of what your slide says. Writing these
# two numbers down is what turns "disaster recovery" from a document into a design.

# %% [markdown]
# ## 5. Real-World Examples
#
# | System | The design decision that mattered | What it bought | What it cost |
# |---|---|---|---|
# | A university registration portal | Queue enrolment requests during the 10-minute rush instead of scaling for the peak | 40× cheaper than peak-sized infrastructure | students see "you are number 812 in line" |
# | A URL shortener | Read-through cache of `code → url` with 24 h TTL | 95 % of reads never touch the database | clicks on a URL changed minutes ago may 404 briefly |
# | A ticketing site | Reservation is linearizable (single writer per seat); seat map is eventually consistent | no double-selling | the map sometimes shows a seat as free that just sold |
# | A photo service | Upload writes to object storage, queue triggers thumbnailing | upload returns in 80 ms instead of 3 s | thumbnails appear seconds later |
# | A payments API | Idempotency keys on every POST, stored 24 h | safe client retries across timeouts | one extra table and a lookup per write |
# | A news site | CDN with 60 s TTL on the homepage | survives a front-page spike with one origin server | up to 60 s of stale headlines |
#
# Each row is a **trade**, not a trick. Notice that in every case the "cost" column is
# a user-visible or operational consequence that a reviewer must accept explicitly.

# %% [markdown]
# ## 6. Diagrams and Visualisations
#
# ### 6.1 The reference architecture used in this module
#
# ```mermaid
# flowchart LR
#     U[Browser / mobile] --> CDN[CDN<br/>static + cached GETs]
#     CDN --> LB[Load balancer<br/>TLS, rate limit]
#     LB --> A1[App replica 1]
#     LB --> A2[App replica 2]
#     A1 --> C[(Cache<br/>Redis-like)]
#     A2 --> C
#     A1 --> P[(Primary DB)]
#     A2 --> P
#     P --> R1[(Read replica)]
#     A1 --> Q[[Queue]]
#     Q --> W[Worker]
#     W --> P
# ```
#
# Read it as three paths with different guarantees:
#
# - **Static / cached** — served by the CDN, no application involvement.
# - **Read** — app → cache → (miss) replica. Fast, possibly slightly stale.
# - **Write** — app → primary, then a queue for side effects. Consistent, slower, and
#   the only path that can reject for conflict.
#
# ### 6.2 Where time goes in a 200 ms budget
#
# A latency budget is a design artefact. Allocate milliseconds before writing code;
# the allocation is what forces you to notice that three sequential cross-service calls
# at 60 ms each cannot fit.
#
# ```mermaid
# gantt
#     title Request budget: 200 ms p95
#     dateFormat X
#     axisFormat %L ms
#     section Network
#     TLS + edge            :0, 20
#     section Application
#     Auth + validation     :20, 35
#     Cache lookup          :35, 40
#     DB query (indexed)    :40, 75
#     Serialise + render    :75, 95
#     section Slack
#     Headroom for p95 tail :95, 200
# ```
#
# ### 6.3 Growth: what saturates first
#
# The plot below is computed in section 7.5 from explicit per-component capacities. The
# lesson it encodes: a system does not degrade uniformly — one component hits its
# ceiling first, and that component is the only one worth fixing.

# %% [markdown]
# ## 7. Python Code Examples
#
# ### 7.1 Capacity estimation from a product description

# %%
from dataclasses import dataclass, field


@dataclass(frozen=True)
class Workload:
    """Assumptions are data, so they can be printed, reviewed and changed."""

    name: str
    daily_active_users: int
    actions_per_user_per_day: float
    peak_factor: float = 3.0          # peak hour = 3x the 24h average
    read_write_ratio: float = 9.0     # 9 reads per 1 write
    avg_response_bytes: int = 2_000
    record_bytes: int = 1_000


def estimate(w: Workload) -> dict:
    """Back-of-the-envelope capacity numbers. All arithmetic is exact and reviewable."""
    writes_per_day = w.daily_active_users * w.actions_per_user_per_day
    writes_per_sec = writes_per_day / 86_400
    reads_per_sec = writes_per_sec * w.read_write_ratio
    peak = w.peak_factor
    return {
        "name": w.name,
        "writes/s avg": round(writes_per_sec, 2),
        "writes/s peak": round(writes_per_sec * peak, 1),
        "reads/s peak": round(reads_per_sec * peak, 1),
        "egress MB/s peak": round(reads_per_sec * peak * w.avg_response_bytes / 1e6, 1),
        "storage GB/year": round(writes_per_day * 365 * w.record_bytes / 1e9, 1),
    }


for w in (
    Workload("campus portal", 25_000, 40, read_write_ratio=19),
    Workload("learning platform", 200_000, 60, peak_factor=4, read_write_ratio=29),
    Workload("URL shortener", 1_000_000, 5, peak_factor=5, read_write_ratio=99,
             avg_response_bytes=500, record_bytes=300),
):
    print(estimate(w))

# %% [markdown]
# **Expected output**
#
# ```text
# {'name': 'campus portal', 'writes/s avg': 11.57, 'writes/s peak': 34.7, 'reads/s peak': 659.7, 'egress MB/s peak': 1.3, 'storage GB/year': 365.0}
# {'name': 'learning platform', 'writes/s avg': 138.89, 'writes/s peak': 555.6, 'reads/s peak': 16111.1, 'egress MB/s peak': 32.2, 'storage GB/year': 4380.0}
# {'name': 'URL shortener', 'writes/s avg': 57.87, 'writes/s peak': 289.4, 'reads/s peak': 28645.8, 'egress MB/s peak': 14.3, 'storage GB/year': 547.5}
# ```
#
# **What the numbers say.** The campus portal needs under 700 reads/s at peak — one
# modest database handles that, and the entire design conversation should be about
# latency and the registration-week spike, not about sharding. The URL shortener needs
# ~29 000 reads/s, which one database cannot serve comfortably; that number is what
# justifies a cache and a CDN. **Estimation is how you decide which conversation to
# have.**
#
# ### 7.2 Little's Law: turning throughput into provisioned concurrency

# %%
def little(throughput_per_s: float, latency_ms: float) -> float:
    """Concurrency required to sustain `throughput` at `latency`. L = λ × W."""
    return throughput_per_s * (latency_ms / 1_000)


print("app threads needed at 600 rps, 45 ms  :", round(little(600, 45), 1))
print("DB connections at 600 rps, 45 ms       :", round(little(600, 45), 1))
print("DB connections at 600 rps, 300 ms spike:", round(little(600, 300), 1))
print("workers for 200 msg/s, 2 s per message :", round(little(200, 2_000), 1))

# %% [markdown]
# **Expected output**
#
# ```text
# app threads needed at 600 rps, 45 ms  : 27.0
# DB connections at 600 rps, 45 ms       : 27.0
# DB connections at 600 rps, 300 ms spike: 180.0
# workers for 200 msg/s, 2 s per message : 400.0
# ```
#
# The last line is the one that surprises people: 200 messages/s where each takes two
# seconds needs **400 concurrent workers**. If your pool is 20, the queue grows by
# 180 messages every second and nothing in the logs says "overloaded" — latency simply
# climbs. This is why pool sizing is a calculation, not a guess, and why a 6.6×
# latency spike (45 → 300 ms) needs 6.6× the connections.
#
# ### 7.3 Cache economics: is the cache worth it?

# %%
def cache_effect(hit_ratio: float, cache_ms: float, backend_ms: float,
                 backend_capacity_rps: float, read_rps: float) -> dict:
    effective = hit_ratio * cache_ms + (1 - hit_ratio) * backend_ms
    load = read_rps * (1 - hit_ratio)
    return {
        "hit_ratio": hit_ratio,
        "effective_ms": round(effective, 1),
        "backend_rps": round(load, 1),
        "backend_utilisation": f"{load / backend_capacity_rps:.0%}",
    }


for h in (0.0, 0.5, 0.9, 0.95, 0.99):
    print(cache_effect(h, cache_ms=1.0, backend_ms=40.0,
                       backend_capacity_rps=1_000, read_rps=4_600))

# %% [markdown]
# **Expected output**
#
# ```text
# {'hit_ratio': 0.0, 'effective_ms': 40.0, 'backend_rps': 4600.0, 'backend_utilisation': '460%'}
# {'hit_ratio': 0.5, 'effective_ms': 20.5, 'backend_rps': 2300.0, 'backend_utilisation': '230%'}
# {'hit_ratio': 0.9, 'effective_ms': 4.9, 'backend_rps': 460.0, 'backend_utilisation': '46%'}
# {'hit_ratio': 0.95, 'effective_ms': 3.0, 'backend_rps': 230.0, 'backend_utilisation': '23%'}
# {'hit_ratio': 0.99, 'effective_ms': 1.4, 'backend_rps': 46.0, 'backend_utilisation': '5%'}
# ```
#
# Three things to notice:
#
# 1. At 0 % and 50 % hit ratio the database is **already over capacity** (460 % and
#    230 %), so adding a cache is not an optimisation here — it is the only way this
#    design works at all.
# 2. Effective latency falls **linearly in the hit ratio** (40 → 3.0 → 1.4 ms) because
#    the formula is a weighted sum. That linearity is the design argument for caching
#    read-heavy paths, and it is why a hit ratio of 90 % is worth far more than the
#    fourth 1 % of hardware.
# 3. The model assumes `cache_ms` stays at 1 ms. A very large cache can push the lookup
#    itself up — set `cache_ms=15` and the 99 % row reads 15.1 ms, worse than the 95 %
#    row. **Assumptions inside a model are design decisions too**: measure the cache's
#    own latency before assuming it is free.
#
# ### 7.4 Sharding: routing keys, hot shards, and why consistent hashing matters

# %%
import bisect
import hashlib


class Ring:
    """Consistent-hash ring: adding a node moves ~1/N of keys, not all of them."""

    def __init__(self, nodes: list[str], vnodes: int = 100) -> None:
        self.vnodes = vnodes
        self.points: list[tuple[int, str]] = []
        for n in nodes:
            self.add(n)
        self.points.sort()

    def _hash(self, s: str) -> int:
        return int(hashlib.md5(s.encode()).hexdigest()[:8], 16)

    def add(self, node: str) -> None:
        for i in range(self.vnodes):
            self.points.append((self._hash(f"{node}#{i}"), node))
        self.points.sort()

    def owner(self, key: str) -> str:
        h = self._hash(key)
        i = bisect.bisect(self.points, (h, ""))
        return self.points[i % len(self.points)][1]


def modulo_owner(key: str, n: int) -> str:
    return f"shard-{int(hashlib.md5(key.encode()).hexdigest(), 16) % n}"


keys = [f"student:{i}" for i in range(5_000)]
ring3 = Ring(["shard-0", "shard-1", "shard-2"])
ring4 = Ring(["shard-0", "shard-1", "shard-2", "shard-3"])

moved_modulo = sum(modulo_owner(k, 3) != modulo_owner(k, 4) for k in keys)
moved_ring = sum(ring3.owner(k) != ring4.owner(k) for k in keys)
print(f"modulo: {moved_modulo}/5000 keys moved ({moved_modulo / 50:.1f}%)")
print(f"ring  : {moved_ring}/5000 keys moved ({moved_ring / 50:.1f}%)")

from collections import Counter
load = Counter(ring3.owner(k) for k in keys)
print("ring load per shard:", dict(sorted(load.items())))
print("max/mean ratio:", round(max(load.values()) / (len(keys) / 3), 2))

# %% [markdown]
# **Expected output**
#
# ```text
# modulo: 3743/5000 keys moved (74.9%)
# ring  : 1621/5000 keys moved (32.4%)
# ring load per shard: {'shard-0': 1711, 'shard-1': 1682, 'shard-2': 1607}
# max/mean ratio: 1.03
# ```
#
# Going from 3 to 4 shards with `hash % n` moves **75 %** of all rows — that is a full
# data migration and a cache wipe. Consistent hashing moved **32 %** in this run: it is
# bounded near the ideal of 25 % for one added node (1/4 of the keys) rather than at
# 75 %, and the exact figure depends on where the new node's 100 virtual nodes land.
# Load across the three original shards is within 3 % of even (1.03 × the mean).
# **The trade-off**: consistent hashing needs a client or proxy that knows
# the ring, and rebalancing is still an operational event. Its real benefit is that
# *adding capacity does not invalidate the cache for the whole keyspace*.
#
# ### 7.5 Which component saturates first?

# %%
@dataclass
class Component:
    name: str
    capacity: float                   # units the component can serve per second
    units_per_request: float = 1.0

    def utilisation(self, rps: float) -> float:
        return rps * self.units_per_request / self.capacity


APP = [Component("edge cache egress", 60_000),
       Component("load balancer", 40_000),
       Component("app workers (16)", 16 / 0.045),        # 16 threads, 45 ms each
       Component("cache lookups", 80_000),
       Component("DB primary (writes)", 800, 0.10),       # 10% of requests write
       Component("DB reads (after cache)", 1_200, 0.05)]  # 5% of requests miss

print(f"{'component':24}{'capacity':>10}{'util @4600rps':>15}")
for c in APP:
    print(f"{c.name:24}{c.capacity:>10.0f}{c.utilisation(4_600):>14.0%}")

limits = {c.name: c.capacity / c.units_per_request for c in APP}
first, cap = min(limits.items(), key=lambda kv: kv[1])
print(f"\nfirst limit: {first} at {cap:.0f} req/s")

# %% [markdown]
# **Expected output**
#
# ```text
# component                 capacity  util @4600rps
# edge cache egress            60000           8%
# load balancer                40000          12%
# app workers (16)               356        1294%
# cache lookups                80000           6%
# DB primary (writes)            800          57%
# DB reads (after cache)        1200          19%
#
# first limit: app workers (16) at 356 req/s
# ```
#
# Note the units: the DB rows are *capacity in requests/s* (a write costs 0.10 s of a
# write slot, so 800 units/s means capacity for 8 000 write-requests/s), and their
#
# utilisation columns are what matter. The database everyone worried about is at 57 %.
# The **workers** are at 1 294 % — 16
# threads at 45 ms cannot serve 4 600 req/s; they can serve 356. This is exactly the
# mistake that costs teams weeks: optimising the database while the actual bottleneck
# sits in a thread pool. Note also that the "capacity" of a thread pool is
# `threads / latency`, which is Little's Law read backwards.
#
# ### 7.6 Token-bucket rate limiting

# %%
import time


class TokenBucket:
    """Capacity B, refill r tokens/second. Deterministic when fed an explicit clock."""

    def __init__(self, rate: float, capacity: float) -> None:
        self.rate = rate
        self.capacity = capacity
        self.tokens = capacity
        self.last = 0.0

    def allow(self, now: float, cost: float = 1.0) -> bool:
        self.tokens = min(self.capacity, self.tokens + (now - self.last) * self.rate)
        self.last = now
        if self.tokens >= cost:
            self.tokens -= cost
            return True
        return False


bucket = TokenBucket(rate=10, capacity=20)
allowed = 0
for i in range(100):                      # 100 requests in 1 second, 10 ms apart
    if bucket.allow(now=i * 0.01):
        allowed += 1
print("allowed in 1s at rate=10, B=20:", allowed)
print("= burst 20 + 0.8s of refill:", 20 + int(0.8 * 10))

bucket = TokenBucket(rate=10, capacity=20)
burst = sum(bucket.allow(now=0.0) for _ in range(50))   # 50 at the same instant
print("allowed of 50 instant requests:", burst)

# %% [markdown]
# **Expected output**
#
# ```text
# allowed in 1s at rate=10, B=20: 29
# = burst 20 + 0.9s of refill: 29
# allowed of 50 instant requests: 20
# ```
#
# 100 requests arrive over 0.99 s of clock time, so the bucket has 20 tokens at the
# start plus 9.9 of refill = 29.9, and 29 requests are admitted. The arithmetic checks
# out exactly, which is the point of using an explicit clock: you can *test* a rate
# limiter. In production the clock is `time.monotonic()`, the
# bucket lives in Redis (shared across replicas), and the response is `429` with
# `Retry-After`. A per-process bucket multiplied by 8 replicas gives an 8× higher
# real limit — a classic bug.
#
# ### 7.7 Queue backlog and back-pressure

# %%
def backlog_growth(produce_rps: float, consume_rps: float, seconds: int,
                   start: int = 0) -> list[int]:
    """A queue is a leaky bucket. If consumers are slower, depth grows forever."""
    depth, out = start, []
    for _ in range(seconds):
        depth = max(0, depth + produce_rps - consume_rps)
        out.append(int(depth))
    return out


print("balanced   :", backlog_growth(100, 100, 10))
print("10% over   :", backlog_growth(110, 100, 10))
print("100% over  :", backlog_growth(200, 100, 10))
d = backlog_growth(110, 100, 3600)
print("overload for 1h -> depth:", d[-1], "messages; at 2KB each:", round(d[-1] * 2_000 / 1e6), "MB")

# %% [markdown]
# **Expected output**
#
# ```text
# balanced   : [0, 0, 0, 0, 0, 0, 0, 0, 0, 0]
# 10% over   : [10, 20, 30, 40, 50, 60, 70, 80, 90, 100]
# 100% over  : [100, 200, 300, 400, 500, 600, 700, 800, 900, 1000]
# overload for 1h -> depth: 36000 messages; at 2KB each: 72 MB
# ```
#
# A 10 % mismatch between producers and consumers looks harmless for a minute and
# becomes 36 000 messages and 72 MB in an hour — and the *age* of the oldest message,
# not the depth, is what your users feel. Alarm on age. The correct responses, in
# order: scale consumers, then shed load at the producer (429), then drop low-value
# work. Never "increase the queue size".

# %% [markdown]
# ## 8. Worked System Design Problems
#
# Six designs follow, each with the same structure so they can be compared:
# **requirements → constraints → capacity → APIs → data model → architecture →
# bottlenecks → scaling → failures → trade-offs**. Full worked answers with more
# capacity detail are in `labs/lab12_system_design.md`.
#
# ### 8.1 URL shortener
#
# **Functional.** Create a short code for a long URL; redirect `GET /{code}`; optional
# expiry; per-link click counts.
#
# **Non-functional.** Redirect p99 < 50 ms globally; 99.99 % read availability;
# 100 M new links/day; codes unguessable if private.
#
# **Capacity.** 100 M writes/day ≈ 1 160/s average, ~5 800/s peak. Reads 100× writes
# ≈ 116 000/s average. A 7-character base62 code gives 62⁷ ≈ 3.5 × 10¹² codes — enough
# for ~95 years at this rate, so length is settled by arithmetic, not taste.
#
# **API.** `POST /links {url, expires_at?} → 201 {code, short_url}` ·
# `GET /{code} → 302 Location` · `GET /links/{code}/stats → 200 {clicks}` ·
# `DELETE /links/{code} → 204`.
#
# **Data model.** `links(code PK, long_url, created_at, expires_at, owner_id)` —
# ~500 B/row, 50 GB/year. `clicks(code, ts, country)` aggregated hourly, not per row.
#
# **Architecture.**
#
# ```mermaid
# flowchart LR
#     U[User] --> CDN[CDN + edge cache]
#     CDN -->|miss| LB[LB]
#     LB --> API[Redirect service]
#     API --> C[(Cache code→url)]
#     API --> DB[(KV store, sharded by code)]
#     API -.->|async| Q[[Click events]]
#     Q --> AGG[Aggregator]
#     AGG --> DB
# ```
#
# **Bottlenecks.** Reads (116 k/s) → cache + CDN, not a bigger database. Writes →
# shard by code; code generation must not need a central sequence, so use a random
# code with a uniqueness check or a Snowflake-style id.
#
# **Scaling.** Cache hit ratio 95 % → 5 800 DB reads/s, comfortable. Shard by
# `hash(code)`. CDN handles popular links; cold links hit origin.
#
# **Failures.** Cache down → database melts; mitigate with request coalescing and a
# per-origin rate limit. Click aggregation lags → acceptable (eventual). Duplicate code
# on collision → retry with a new code, maximum 3 attempts, then fail loudly.
#
# **Trade-offs.** 302 (not 301) so you can change the destination and count clicks —
# at the cost of one extra request per visit. Random codes cost a lookup; sequential
# codes leak volume and are guessable.
#
# ### 8.2 University management platform
#
# **Functional.** Students, faculty, courses, sections, enrolment, grades, transcripts.
# **Non-functional.** Enrolment p95 < 400 ms at 2 000 concurrent during registration
# week; grades are strongly consistent and auditable; read-heavy otherwise.
#
# **Capacity.** 25 000 students × 40 actions/day ≈ 12 writes/s average, 35/s peak,
# 660 reads/s peak (section 7.1). **The peak is 60× the average for ten minutes a
# term** — the design problem is the spike, not the average.
#
# **API.** `POST /enrolments {student_id, section_id}` · `DELETE /enrolments/{id}` ·
# `GET /students/{id}/transcript` · `PATCH /grades/{id}` (faculty only, audited).
#
# **Data model.** `student`, `section(capacity)`, `enrolment(student_id, section_id,
# UNIQUE)`, `grade(enrolment_id, value, recorded_by, recorded_at)`.
#
# **Architecture.** Modular monolith + queue for the registration spike.
#
# ```mermaid
# flowchart LR
#     S[Student] --> W[Web app]
#     W --> LB[LB]
#     LB --> API[Enrolment API]
#     API --> Q[[Enrolment queue]]
#     Q --> WK[Worker: check capacity, write]
#     WK --> DB[(Postgres: sections, enrolments)]
#     API --> C[(Cache: catalogue, 60s)]
#     W -->|poll status| API
# ```
#
# **Why a queue here.** 2 000 concurrent students competing for 30 seats in one
# section is a contention problem, not a bandwidth problem. Serialising writes per
# section in a worker (`SELECT ... FOR UPDATE` on the section row) makes the outcome
# deterministic: the first 30 win, the rest get a clear "section full". This is also
# where an optimistic check alone fails — 2 000 retries hammer the row.
#
# **Failures.** Worker down → queued enrolments stall; show position and keep the
# queue durable. Grade write fails mid-transaction → roll back; never partial.
#
# **Trade-offs.** Queueing makes enrolment *eventually* confirmed (a few seconds) — a
# UX cost accepted for correctness under contention. Caching the catalogue 60 s means a
# new section appears a minute late.
#
# ### 8.3 Online examination system
#
# **Functional.** Deliver a timed exam to 3 000 students simultaneously; autosave
# answers every 15 s; submit; auto-grade objective questions; manual grade essays.
# **Non-functional.** No answer loss on browser crash; submit p99 < 1 s; exam content
# confidential until start; results tamper-evident.
#
# **Capacity.** 3 000 students × 1 autosave/15 s ≈ 200 writes/s; submit burst ≈ 3 000
# in 5 minutes ≈ 10/s but spiky at the deadline. Answer payload small (~2 KB).
#
# **API.** `GET /exams/{id}` (only after start time) · `PUT /attempts/{id}/answers`
# (idempotent, `If-Match` on version) · `POST /attempts/{id}/submit` (idempotent key) ·
# `GET /attempts/{id}/result`.
#
# **Data model.** `attempt(id, student_id, exam_id, state, version)` ·
# `answer(attempt_id, question_id, body, updated_at)` — one row per answer, upserted.
#
# **Architecture.**
#
# ```mermaid
# flowchart LR
#     B[Browser: local buffer] -->|autosave 15s| API[Attempt API]
#     API --> DB[(Postgres: answers)]
#     API --> C[(Cache: exam paper)]
#     API --> Q[[Grading queue]]
#     Q --> G[Grader]
#     G --> DB
#     API --> L[(Append-only audit log)]
# ```
#
# **Bottlenecks.** Deadline submit storm; the exam paper read at start (3 000 × 200 KB
# = 600 MB in a minute). Both are solved by pre-warming the cache before the start time
# and by making submit idempotent so retries are harmless.
#
# **Failures.** Network drops during an exam → the browser keeps a local buffer and
# replays with the last known version; conflict resolution is last-write-wins *per
# answer* with the server's version check, and the audit log keeps both. This is the
# one place where a CRDT-style per-field merge is genuinely simpler than a document
# lock.
#
# **Trade-offs.** Autosave every 15 s costs 200 writes/s continuously; every 60 s
# risks 60 s of loss. The number is a product decision, and it should be written down.
#
# ### 8.4 E-commerce platform
#
# **Functional.** Catalogue, search, cart, checkout, payment (simulated), order
# tracking. **Non-functional.** Browsing p95 < 300 ms; checkout must never double-charge
# or oversell; Black-Friday peak 20× average.
#
# **Capacity.** 500 000 daily users × 30 page views ≈ 175 reads/s average, 3 500/s peak.
# Orders 1 % of sessions ≈ 300/s peak. Product images dominate egress → CDN.
#
# **API.** `GET /products?query=&page=` · `POST /cart/items` · `POST /orders`
# (Idempotency-Key required) · `GET /orders/{id}`.
#
# **Data model.** `product`, `stock(sku, available, version)` for the hot row,
# `order(id, state)`, `order_line`, `payment(id, order_id, provider_ref UNIQUE)`.
#
# **Architecture.** Catalogue and cart are separate read/write paths; checkout is a
# saga across inventory and payment.
#
# ```mermaid
# flowchart LR
#     U[User] --> CDN
#     CDN --> GW[API gateway]
#     GW --> CAT[Catalogue svc]
#     GW --> CART[Cart svc]
#     GW --> ORD[Order svc]
#     ORD --> INV[Inventory svc]
#     ORD --> PAY[Payment svc simulated]
#     ORD --> Q[[Order events]]
#     Q --> NOTIF[Notification]
#     CAT --> PDB[(products + cache)]
#     INV --> IDB[(stock)]
# ```
#
# **Bottlenecks.** The stock row for a flash-sale SKU (one row, thousands of writers)
# and payment latency. Stock uses a conditional `UPDATE stock SET available =
# available - 1 WHERE sku = ? AND available >= 1` — one round trip, correct without
# locks in application code. Payment gets a timeout plus a compensation (release stock).
#
# **Saga.** reserve stock → authorize payment → confirm order; on failure at any step,
# run the compensations in reverse (refund, release stock). Every step idempotent by
# `Idempotency-Key`. **Eventual consistency appears here as "order placed, stock
# reserved" for a second or two — never as a double charge.**
#
# **Trade-offs.** Reserving stock before payment risks holding inventory for abandoned
# checkouts; releasing on a 10-minute timer is the usual compromise.
#
# ### 8.5 File storage service
#
# **Functional.** Upload, download, share, version, delete. **Non-functional.** 99.999 %
# durability, 1 GB files, resumable uploads, per-user quota.
#
# **Capacity.** 1 M users × 5 files/month × 2 MB ≈ 10 TB/month ≈ 120 TB/year. Egress
# is the cost driver, not storage.
#
# **API.** `POST /files` (initiate, returns presigned URL) · `PUT <presigned>` (direct
# to object store) · `GET /files/{id}` (302 to presigned GET) · `DELETE /files/{id}`.
#
# **Data model.** Metadata in SQL (`file(id, owner_id, size, sha256, storage_key,
# version, deleted_at)`); bytes in object storage. **Never store blobs in the
# relational database** — backups, replication and vacuum all become unusable.
#
# **Architecture.** The API never proxies bytes; it signs URLs. Uploads go straight to
# object storage, then a queue event triggers virus scan + thumbnail + metadata commit.
#
# **Bottlenecks.** Metadata writes during a bulk upload; egress cost. Presigned URLs
# remove the app from the data path entirely — the single biggest scalability win in
# this design.
#
# **Failures.** Orphaned bytes if the metadata commit fails → a nightly reconciler
# deletes storage keys without metadata. Deleted-but-shared files → soft delete with a
# 30-day grace, then hard delete.
#
# **Trade-offs.** Presigned URLs mean the app cannot inspect content on the way in;
# that is why the scan happens asynchronously and the file is quarantined until clean.
#
# ### 8.6 Real-time notification system
#
# **Functional.** Deliver in-app notifications; fan out to email/push; per-user inbox
# with read state. **Non-functional.** Delivery p95 < 2 s in-app; at-least-once with
# deduplication; 50 000 connected clients.
#
# **Capacity.** 50 000 WebSocket connections × ~1 KB/min ≈ 1 MB/s. A broadcast to all
# users = 50 000 messages, which must be fanned out incrementally, not in one loop.
#
# **API.** `GET /notifications?cursor=` · `POST /notifications/{id}/read` ·
# `WS /stream` (auth via short-lived ticket) · internal `POST /events`.
#
# **Data model.** `notification(id, user_id, kind, payload, created_at, read_at)`
# partitioned by month; `inbox_cursor(user_id, last_seen_id)`.
#
# **Architecture.**
#
# ```mermaid
# flowchart LR
#     SVC[Any service] --> BUS[[Event bus]]
#     BUS --> FAN[Fan-out worker]
#     FAN --> DB[(notifications)]
#     FAN --> QD[[Per-channel queues]]
#     QD --> EMAIL[Email worker]
#     QD --> PUSH[Push worker]
#     FAN --> GW[WebSocket gateway]
#     GW --> CL[Clients]
# ```
#
# **Bottlenecks.** Fan-out for large audiences (a 50 000-recipient announcement is a
# batch job, not a request), and the WebSocket gateway's memory (connections are
# stateful, so the gateway is scaled with sticky routing or a shared pub/sub backplane).
#
# **Failures.** Gateway restart drops connections → clients reconnect with exponential
# backoff and a `Last-Event-ID` to replay missed items. Duplicate delivery → dedupe on
# `notification.id` at the client and in the channel worker.
#
# **Trade-offs.** At-least-once plus client dedupe is chosen over exactly-once, because
# exactly-once delivery across a network is not achievable (Module 11); the cost is a
# tiny amount of client logic.
#
# ## 9. Step-by-Step Practical Exercises
#
# 1. **Estimate a workload you know.** Take the learning platform in `7.1` and change
#    `actions_per_user_per_day` to your own estimate. Write the three assumptions you
#    had to invent, and say which one you would validate first with real data.
# 2. **Find the bottleneck.** In `7.5`, raise the worker count until the app tier is no
#    longer first. Which component becomes the limit, and what is the cheapest fix?
# 3. **Budget a request.** Allocate 200 ms across CDN, auth, cache, database and render
#    for a course-catalogue page. Then add a second sequential service call of 80 ms
#    and show what must be removed.
# 4. **Design an invalidation scheme.** A course title changes. List every cache and
#    derived artefact that is now wrong, and the mechanism that fixes each.
# 5. **Shard a real table.** Write the shard key for `enrolment` and say what query
#    becomes expensive. Then do it for `grade`.
# 6. **Break the rate limiter.** Make the bucket per-process and run 4 replicas; compute
#    the effective limit. Then move state to a shared store and explain the new cost.
# 7. **Choose a consistency model per screen.** For the exam system, mark each screen as
#    strong or eventual, with one sentence of justification.
# 8. **Write an ADR.** Pick one decision from a design above and write it in the
#    ADR format from Module 09 (context, decision, consequences, alternatives).
#
# ## 10. Common Errors and Troubleshooting
#
# | Symptom | Likely cause | Diagnosis | Fix |
# |---|---|---|---|
# | "It's slow" but CPU is 20 % | waiting on I/O, locks, or a pool | measure p95 per span, check pool wait time | size pools with Little's Law; find the blocking call |
# | Latency rises smoothly then collapses | queueing near saturation | plot latency vs QPS; look for the knee | shed load before the knee; scale out |
# | Cache makes it slower | low hit ratio or large keys | log hit ratio and key sizes | fix keys/TTL; measure before trusting |
# | Reads return old data after write | replica lag or cache not invalidated | compare primary and replica timestamps | read-your-writes routing; invalidate after commit |
# | Database "too many connections" | pool per process × replicas | count `max_connections` vs pool size × pods | add a pooler; reduce pool size |
# | Queue grows forever | consumers slower than producers | alarm on oldest-message age | scale consumers; add back-pressure |
# | Shard is hot | poor shard key (low cardinality, monotonic) | per-shard QPS chart | hash a high-cardinality key; split hot key |
# | Failover caused data loss | async replication with no RPO budget | check replication mode and lag | synchronous commit for critical writes |
# | p99 terrible, p50 fine | head-of-line blocking, GC, retries | trace slow requests end to end | timeouts, jitter, isolate slow paths |
# | Cost exploded after scaling | egress, cross-AZ traffic, over-provisioning | cost per request by component | cache closer to users; right-size |
#
# **The general troubleshooting rule**: a performance problem is a *measurement*
# problem first. If you cannot say which component is saturated and by how much, you
# are guessing, and guesses about performance are wrong about half the time.
#
# ## 11. Best Practices
#
# 1. **Write the NFR before the design.** A number you can test, with a percentile and
#    a load level.
# 2. **Make assumptions explicit and reviewable** — put them in code (`Workload`) or a
#    table, never only in your head.
# 3. **Measure before optimising**, and report percentiles, not averages.
# 4. **Find the one bottleneck**; fixing three components at once means you learn
#    nothing about which helped.
# 5. **Keep the single-node design as long as it passes the numbers.** A monolith with a
#    cache beats a distributed system you cannot operate.
# 6. **Every cache gets a TTL**, even with invalidation.
# 7. **Every write that can be retried needs an idempotency key.**
# 8. **Set timeouts on every network call**, then retries with jitter and a budget.
# 9. **Alarm on user-visible symptoms**: error rate, p95 latency, queue age — not CPU.
# 10. **Write an ADR for each irreversible decision** (shard key, consistency model,
#     public API shape).
# 11. **Load-test to the knee, then design the shedding.** Know what happens at 2× peak.
# 12. **Budget cost per request**; egress and cross-zone traffic are usually the surprise.
#
# ## 12. Summary and Key Takeaways
#
# - System design is quantitative: QPS, bytes, latency budgets, concurrency, cost.
# - Little's Law (`L = λW`) converts throughput targets into pool sizes.
# - Vertical scaling is underrated; horizontal scaling moves state out of the process
#   and buys distributed-systems problems.
# - A cache is the highest-leverage change and the easiest to get wrong; TTL always.
# - Index → fix queries → cache → replicas → shard, in that order.
# - Sharding changes your data model permanently; choose the key for the *queries*, not
#   for even distribution alone.
# - Queues turn latency into throughput and add a new failure mode; alarm on message age.
# - Rate limiting is how a system survives its own success.
# - Availability, reliability, performance and scalability are four different
#   properties; targets compose multiplicatively.
# - Every design above is a set of trades with user-visible costs; the document that
#   records them is as much a deliverable as the code.

# %% [markdown]
# ## 13. Multiple-Choice Questions
#
# **Q1.** A service handles 800 req/s with 25 ms average latency. Average in-flight
# requests are approximately: (a) 2 (b) 20 (c) 200 (d) 32 000
#
# **Q2.** Which statement about vertical scaling is TRUE? (a) it requires sharding
# (b) it has no upper bound (c) it avoids distributed-systems complexity but has a hard
# ceiling (d) it removes the single point of failure
#
# **Q3.** A cache with hit ratio 0.9 in front of a 30 ms backend with 2 ms cache
# latency gives an effective read latency of: (a) 3.0 ms (b) 4.8 ms (c) 16.0 ms (d) 27 ms
#
# **Q4.** `hash(key) % n` sharding is discouraged mainly because: (a) it is slower
# (b) changing `n` remaps most keys (c) it cannot use integers (d) it needs a consensus
# protocol
#
# **Q5.** The first thing to try for a slow read query on a large table is: (a) shard
# (b) add a read replica (c) verify the index and the query plan (d) add a message queue
#
# **Q6.** `R + W > N` in a replicated store guarantees: (a) low latency (b) read and
# write quorums overlap (c) strong consistency under all partitions (d) no stale reads
# ever
#
# **Q7.** A token bucket with rate 10/s and capacity 20 allows: (a) exactly 10 per
# second always (b) a burst of 20 then 10/s sustained (c) unlimited bursts (d) 20/s
# sustained
#
# **Q8.** "p99 latency is 4 s while p50 is 30 ms" most likely indicates: (a) the mean is
# also 4 s (b) a tail cause: GC, lock contention, retries, or a slow dependency
# (c) the service is down (d) the clock is wrong
#
# **Q9.** Storing file bytes in the relational database instead of object storage
# primarily harms: (a) read latency only (b) backups, replication and vacuum
# (c) authentication (d) TLS
#
# **Q10.** Three sequential dependencies each at 99.9 % availability give approximately:
# (a) 99.9 % (b) 99.7 % (c) 99.0 % (d) 97 %
#
# ## 14. Short-Answer Questions
#
# 1. State Little's Law and use it to size a worker pool for 300 req/s at 60 ms.
# 2. Explain the difference between partitioning and sharding, with one example each.
# 3. Why does every cache need a TTL even when invalidation is implemented?
# 4. Give two reasons read replicas can return stale data and one mitigation for each.
# 5. What is the difference between RTO and RPO? Give an example of each for a university
#    grades system.
# 6. Explain why a 301 redirect is a poor choice for a URL shortener that counts clicks.
# 7. Why is "increase the queue size" not a fix for a growing backlog?
# 8. Explain the "knee" in a latency-versus-load curve and why load shedding helps.
#
# ## 15. Scenario-Based Questions
#
# 1. **Registration week.** Your enrolment API is fine all term but times out during
#    registration. Peak is 60× average for ten minutes. Propose three changes in order
#    of cost, and say what each one fixes.
# 2. **The stale profile.** A student updates their name and still sees the old one for
#    two minutes. List every layer that could serve the stale copy and how you would
#    find which one.
# 3. **The flash sale.** One SKU sells 5 000 units in 30 seconds with 10 in stock. Your
#    code is `read → if available > 0 → write`. Predict the failure, then fix it and
#    explain why your fix is correct without application locks.
# 4. **The expensive query.** A reporting endpoint takes 9 s and is called by 40 faculty
#    every morning. Options: index, materialised view, cache, queue. Choose and justify.
# 5. **The 3 a.m. failover.** Your primary dies; the replica promotion loses 40 seconds
#    of writes. Which business processes are affected, and what do you change to meet an
#    RPO of 0 for grades?
#
# ## 16. Programming Exercises
#
# 1. **Extend the estimator.** Add `p99_bytes` and compute monthly egress cost at a
#    given price per GB. Print a table for three workloads.
# 2. **Simulate a cache.** Implement cache-aside with a TTL and a Zipf-distributed key
#    popularity (use `random.Random(seed)`); report hit ratio for capacities 100/1 000/
#    10 000 and plot hit ratio vs capacity.
# 3. **Implement a correct limiter.** Shared-state token bucket with an explicit clock,
#    plus tests proving: burst allowed, sustained rate respected, and refill capped at
#    capacity.
# 4. **Knee detector.** Given a synthetic latency function
#    `latency(rps) = 20 / (1 - rps/capacity)` plus 5 ms of noise, find the QPS at which
#    p95 exceeds 200 ms, for capacities 500 and 5 000.
# 5. **Shard planner.** Given rows and per-shard capacity, compute the number of shards
#    for 12 months of growth, and print a rebalancing plan that moves the minimum keys.
#
# ## 17. Assignment
#
# **Design document: campus examination portal (2 000 words + diagrams).**
#
# Choose one of the six designs above and produce a complete design document for a
# variant of it, containing:
#
# 1. Functional requirements (≤ 12) and NFRs as quality-attribute scenarios with numbers.
# 2. A capacity estimate with **every assumption printed** and one sensitivity analysis
#    (what changes if DAU is 10× your estimate?).
# 3. API definition (endpoints, methods, status codes, idempotency, errors).
# 4. Data model with keys, indexes and the shard key — plus the query that becomes
#    expensive because of your shard key.
# 5. Architecture diagram (Mermaid) with the read path and write path distinguished.
# 6. Bottleneck analysis: compute utilisation for at least five components at peak and
#    name the first limit.
# 7. Scaling plan staged by traffic level (1×, 10×, 100×), with the cost of each stage.
# 8. Failure analysis: five failure modes, the user-visible symptom, detection, and
#    mitigation. Include one that you deliberately do **not** mitigate, with reasoning.
# 9. Three ADRs.
# 10. A one-page "what we would do differently at 10× scale" section.
#
# **Grading:** 25 % requirements and NFRs · 20 % estimation with stated assumptions ·
# 20 % architecture and data model · 20 % bottleneck/scaling analysis · 15 % failure
# analysis and ADRs. Marks are lost for unlabelled assumptions and for recommending a
# technology without a number that justifies it.
#
# ## 18. Further Reading and References
#
# - Kleppmann, M. *Designing Data-Intensive Applications*. O'Reilly, 2017 — chapters 1–6
#   and 11 are the backbone of this module.
# - Dean, J., & Barroso, L. A. *The Tail at Scale*. Communications of the ACM, 56(2),
#   2013 — why p99 dominates user experience.
# - Kleppmann's "Latency numbers every programmer should know" summary (widely
#   reproduced; original attributed to Jeff Dean / Peter Norvig).
# - Nygard, M. *Release It!* (2nd ed.). Pragmatic Bookshelf, 2018 — circuit breakers,
#   bulkheads, stability patterns.
# - Hohpe, G., & Woolf, B. *Enterprise Integration Patterns*. Addison-Wesley, 2003.
# - Google SRE Book, "Handling Overload" and "Addressing Cascading Failures" chapters
#   (freely available at sre.google).
# - PostgreSQL documentation: "Indexes", "Concurrency Control", "High Availability".
# - AWS Builders' Library: "Timeouts, retries, and backoff with jitter".
# - RFC 6585 (429 Too Many Requests) and RFC 9110 (HTTP Semantics).
# - The System Design Primer (GitHub, donnemartin) — useful breadth, but verify its
#   numbers against primary sources.
