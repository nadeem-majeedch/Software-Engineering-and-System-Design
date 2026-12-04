# System Design Reference (and Interview Guide)

This document is for two audiences: students revising Module 12, and anyone preparing for a
system-design interview. The method is the same; only the time budget differs.

## 1. The 45-minute method

| Minutes | Step | What you produce |
|---|---|---|
| 0–5 | Clarify requirements | 5–8 functional requirements, 3–5 non-functional with numbers |
| 5–10 | Estimate | QPS, storage, bandwidth; state assumptions aloud |
| 10–15 | API and data model | 4–6 endpoints; main tables with keys |
| 15–25 | High-level design | boxes and arrows: client, edge, app, cache, DB, queue |
| 25–35 | Deep dive | the one component the interviewer cares about |
| 35–40 | Bottlenecks and scaling | what saturates first; how you scale it |
| 40–45 | Failures and trade-offs | 3 failure modes and what the user sees |

**The most common failure is skipping step 1.** A candidate who designs a globally
distributed system for 500 users has demonstrated that they do not ask questions.

## 2. Estimation cheat sheet

- Seconds per day: 86 400 ≈ 10⁵.
- 1 M requests/day ≈ 12 req/s average.
- Peak ≈ 2–5× average (state your factor).
- 1 KB × 1 M = 1 GB. 1 KB/s × 86 400 ≈ 84 MB/day.
- Storage/year = daily writes × 365 × record size.
- One modern server: ~10k simple req/s, ~1k DB writes/s (order of magnitude, verify).
- Memory bandwidth and cache: 100× faster than SSD, 1000× faster than network disk.
- Latency: memory 100 ns, SSD 16 µs, same-DC RTT 0.5 ms, cross-continent 60–150 ms.

Always write the arithmetic where the interviewer can see it, and label each assumption.

## 3. Numbers worth knowing by heart

| Fact | Value | Why it matters |
|---|---|---|
| 62⁷ | ≈ 3.5 × 10¹² | URL shortener code space |
| 2³² | 4.29 × 10⁹ | 32-bit id exhaustion |
| 99.9 % availability | 43 min/month downtime | SLO arithmetic |
| 99.99 % | 4.3 min/month | four nines needs automation |
| Three 99.9 % deps in series | 99.7 % | availability composes multiplicatively |
| `R + W > N` | quorum overlap | consistency design |

## 4. The six canonical problems (Module 12 §8 has full answers)

| Problem | The one insight examiners look for |
|---|---|
| URL shortener | reads ≫ writes → cache + CDN; code space sized by arithmetic; 302 to keep click counts |
| University platform | the spike (registration week) is the design problem; serialize per section |
| Online exams | autosave idempotency and per-answer conflict resolution; pre-warm the paper |
| E-commerce | stock is one hot row → conditional update; checkout is a saga with compensations |
| File storage | presigned URLs keep bytes out of the app; metadata in SQL, blobs in object storage |
| Notifications | fan-out is a batch job; WebSocket gateway is stateful; dedupe at the client |

## 5. Recurring building blocks

**Cache.** Cache-aside is the default. Always set a TTL. Invalidate after commit. Versioned
keys prevent a stale write from winning.

**Queue.** Use it when the user does not need the answer now. Alarm on message *age*.
Back-pressure before the backlog becomes hours deep.

**Sharding.** Shard late, shard by a key that matches the dominant query, expect a hot
shard. Consistent hashing limits key movement, not operational pain.

**Read replica.** Buys read throughput; costs staleness. Route read-your-writes to the
leader.

**Load balancer.** Health checks and removal matter more than the algorithm.

**CDN.** A cache you do not operate. Cache-control is the invalidation interface.

**Rate limiter.** Token bucket; shared state across replicas; 429 with `Retry-After`.

## 6. Trade-off vocabulary that signals seniority

- "That buys X at the cost of Y, and I would accept it because Z."
- "This is eventually consistent; the user sees `PENDING` for about two seconds."
- "I would not shard yet: at 700 reads/s one indexed Postgres instance is fine."
- "The failure mode here is a stale read, which is acceptable for a catalogue but not for
  a seat reservation."
- "I would measure before optimising; the thread pool, not the database, is the first
  bottleneck in my estimate."

## 7. Anti-patterns in interviews

| Anti-pattern | Why it fails |
|---|---|
| Naming technologies without numbers | shows vocabulary, not reasoning |
| Designing for Google scale at 1 000 users | ignores requirements |
| No failure discussion | the interviewer's next question is always "what if X dies?" |
| Ignoring the read/write ratio | leads to the wrong cache and DB choices |
| Hand-waving consistency | "we'll make it consistent" is not a design |
| Never mentioning monitoring | operability is part of the design |

## 8. A compact worked example: URL shortener

**Requirements.** Create short links; redirect; optional expiry; click counts. 100 M
creates/day; 100× reads; p99 redirect < 50 ms; 99.99 % read availability.

**Estimate.** 100 M/day ≈ 1 160 writes/s, ~5 800 peak. Reads ≈ 116 000/s average. Codes:
62⁷ ≈ 3.5 × 10¹², ~95 years at this rate. Storage ≈ 500 B × 100 M × 365 ≈ 18 TB/year.

**API.** `POST /links` → 201 `{code}`; `GET /{code}` → 302; `GET /links/{code}/stats`.

**Data.** `links(code PK, long_url, expires_at)` sharded by `hash(code)`; click events
aggregated per hour, not per row.

**Design.** CDN → LB → redirect service → cache (95 % hit) → KV store. Writes publish click
events to a queue.

**Bottleneck.** Reads: 116 k/s exceeds one database, so cache + CDN are mandatory, not
optional. Writes: shard by code; generate codes randomly with a uniqueness check to avoid a
central sequence.

**Failures.** Cache outage → database melts; mitigate with request coalescing and a rate
limit. Aggregation lag → acceptable. Code collision → retry up to 3 times, then fail.

**Trade-off.** 302 rather than 301: one extra request per visit, in exchange for changing
destinations and counting clicks.

## 9. Practice plan

1. Redo one design from Module 12 §8 in 20 minutes, out loud, with the timer visible.
2. Have someone interrupt with "what if the cache dies?" and answer for 3 minutes.
3. Write the estimate first, every time — it is the step students skip under pressure.
4. Review your own answer against the anti-pattern table above.
