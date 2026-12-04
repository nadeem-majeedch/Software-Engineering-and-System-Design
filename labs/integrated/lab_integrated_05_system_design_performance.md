# Integrated Lab 5 — System Design + Scalability + Performance

**Modules:** 11, 12, 06 · **Time:** 5 hours · **Weight:** 10 marks (of the integrated set)

## Objectives

Measure a real system under load, find its actual bottleneck, fix the *right* one, and prove the
improvement with numbers.

## Scenario

You are given (or you build) a small HTTP service that serves a "course catalogue" from SQLite:
one endpoint returning a list of courses with their sections. It is correct and slow.

## Tasks

### Task 1 — Baseline measurement (2 marks)

Write a load generator (standard library `threading` + `http.client`, or `httpx`) that issues N
requests with C concurrent clients and records per-request latency. Report **p50, p95, p99** and
throughput at C = 1, 8, 32.

Include the measurement script and its real output. State clearly what machine you ran it on.

### Task 2 — Find the bottleneck (2 marks)

Instrument: count database queries per request, time the query, and time serialisation. Produce
a table showing where the milliseconds go at C = 32. Name the dominant cost and explain why it
is not necessarily the one you expected.

### Task 3 — Fix and re-measure (2 marks)

Apply **one** change at a time and re-measure after each:

1. add the missing index (or fix an N+1 query);
2. add a cache with a TTL for the catalogue;
3. add pagination with a bounded page size.

For each: the before/after p95 and throughput, and whether the change moved the bottleneck
elsewhere. A change with no measurable improvement must be reverted and reported as such.

### Task 4 — Capacity model (2 marks)

Using your measurements, compute:

- requests/s per instance at p95 ≤ 200 ms;
- the number of instances needed for 10 000 users with a 20× peak factor (state every
  assumption);
- the load at which your *next* bottleneck appears, with the calculation.

### Task 5 — Failure and degradation (2 marks)

Show what happens when:

1. the cache is emptied (cold start) — measure the p95 during warm-up;
2. the database is locked by a long write — does the API return 503/504 or hang?
3. request rate exceeds capacity — is there any load shedding, or does latency grow unbounded?

Then add **one** protection (a timeout, a bounded queue, or a rate limiter) and measure the
effect.

## Expected results

| Artefact | Quality bar |
|---|---|
| Baseline | p50/p95/p99 + throughput at three concurrency levels, with hardware stated |
| Bottleneck | query count per request and a time breakdown table |
| Optimisation | before/after numbers per change; reverted changes reported |
| Capacity | arithmetic shown; peak factor stated; next bottleneck identified |
| Degradation | three scenarios measured; one protection added and measured |

## Testing instructions

Run each measurement three times and report the median run; discard the first (warm-up) run and
say so. Never compare numbers from different machines or different concurrency levels.

> **Honesty requirement:** if a change made things worse, report it. A lab that reports only
> improvements is not a measurement lab.

## Deliverables

`loadtest.py`, `results.md` (tables + graphs optional), `capacity.md`, and the service with the
optimisations applied.

## Assessment criteria

| Criterion | Marks |
|---|---|
| Measurement method sound, hardware and warm-up stated | 2 |
| Bottleneck identified from data, not guessed | 2 |
| One-change-at-a-time optimisation with before/after numbers | 2 |
| Capacity model with visible assumptions | 2 |
| Degradation behaviour measured; protection added and evaluated | 2 |

## Extension activities

1. Add a second instance behind a simple round-robin proxy and re-measure; explain the result.
2. Add a read replica (simulated by a second SQLite file) and route catalogue reads to it.
3. Compute the cost per 1 000 requests before and after caching, using published prices.
