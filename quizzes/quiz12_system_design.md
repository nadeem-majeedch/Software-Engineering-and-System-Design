# Quiz 12 — System Design and Scalability

**Module 12 · 10 MCQs + 5 scenario questions · 20 minutes · Open book**

## Part A — Multiple choice

**1.** A service handles 500 req/s with 40 ms latency. Average in-flight requests are:
(a) 2 (b) 20 (c) 200 (d) 12 500

**2.** Little's Law implies that if latency triples at the same throughput, you need:
(a) the same concurrency (b) three times the concurrency (c) one third (d) nothing changes

**3.** The first thing to check for a slow read query is:
(a) sharding (b) the query plan and indexes (c) a bigger server (d) a message queue

**4.** Consistent hashing helps because:
(a) it is faster to compute (b) adding a node moves a fraction of keys instead of most of them
(c) it removes hot keys (d) it replaces replication

**5.** A cache with hit ratio 0.9 in front of a 100 ms backend with 2 ms cache latency gives roughly:
(a) 10 ms (b) 11.8 ms (c) 50 ms (d) 90 ms

**6.** Offset pagination's weakness is:
(a) it needs an index (b) rows shift when data changes, causing skips or duplicates (c) it cannot
sort (d) it is slower to write

**7.** A growing queue is fixed by:
(a) a larger queue (b) matching consumer capacity to producer rate, or shedding load (c) more
retries (d) a longer timeout

**8.** Sharding should be adopted when:
(a) the table exceeds 10 000 rows (b) write throughput or data size genuinely exceeds one node
(c) reads are slow (d) you have microservices

**9.** Three sequential dependencies at 99.9 % availability each give approximately:
(a) 99.9 % (b) 99.7 % (c) 99.0 % (d) 97.0 %

**10.** RPO measures:
(a) how long recovery takes (b) how much data may be lost, in time (c) the number of replicas
(d) the cache hit ratio

## Part B — Scenario questions

**B1.** Estimate QPS and storage for a campus portal: 25 000 students, 40 actions/day, 95 % reads,
peak factor 3, 1 KB per record. Show the arithmetic.

**B2.** A page is 40 % slower after adding a cache. Give three plausible causes and the measurement
that distinguishes them.

**B3.** Your primary database is at 85 % CPU at peak and reads dominate. List, in order, four
actions and say what each buys.

**B4.** A flash sale sells 5 000 units of a 10-unit SKU in 30 seconds. Describe the failure and the
one database-level fix, and explain why an application lock is wrong here.

**B5.** Your service must survive the loss of one availability zone. Describe the minimum design and
the two numbers you must state.
