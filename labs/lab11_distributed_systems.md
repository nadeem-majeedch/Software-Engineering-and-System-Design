# Lab 11 — Proving Distributed-Systems Properties

**Module:** 11 · **Time:** 3 hours · **Weight:** 10 marks

## Objectives

1. Demonstrate that a network fault produces *silent* inconsistency, not an error.
2. Implement idempotent message handling that survives a crash.
3. Verify quorum arithmetic and explain what it does and does not guarantee.
4. Apply a fencing token to prevent a superseded leader from writing.

## Background

You are given a small replicated key-value store in the notebook: one leader, N followers, a
configurable replication delay, and quorum reads. It is a teaching model, not a database — the
point is to *observe* behaviours that are usually hidden behind a client library.

## Required tools

- Python 3.10+ (standard library only).
- Notebook `notebooks/SE11_Distributed_Systems.ipynb`, sections 7.1–7.6.

## Tasks

### Task 1 — Observe a stale read (2 marks)

Configure replication delay so a write reaches the leader immediately and followers after two
ticks. Perform: write, immediate follower read, quorum read with `R = 1`, then `R = 2`.
Record the four results in a table and explain in ≤ 100 words why no error was raised.

**Acceptance:** your table shows a stale value with no exception, and the quorum read with
`R = 2` returns the fresh value.

### Task 2 — Quorum arithmetic (2 marks)

For `N` from 3 to 5 and all `W`, `R` from 1 to `N`, tabulate whether `R + W > N`. Mark three
configurations that look reasonable but provide no guaranteed overlap, and explain the
practical consequence of each with a concrete example (an item added to a cart, a seat sold).

### Task 3 — Idempotency under crash (3 marks)

Implement a handler with an idempotency table and a simulated crash **between** applying the
effect and recording the id. Show that:

1. without durability, a redelivery applies the effect twice;
2. recording the id in the same transaction as the effect fixes it;
3. the fixed version is safe when the message is delivered three times.

**Acceptance:** a test asserts the effect count is exactly 1 for 3 deliveries, and a test
reproduces the double-apply for the broken version.

### Task 4 — Fencing tokens (2 marks)

Implement a lock service that issues monotonically increasing tokens, and a storage layer that
rejects a write whose token is older than the last accepted one. Simulate: leader A takes the
lock (token 7), pauses; B takes it (token 8) and writes; A resumes and writes. Show that A's
write is rejected and B's data survives.

**Acceptance:** the final state contains B's write, and A receives a rejection it can log.

### Task 5 — Report (1 mark)

One page: the three failure modes you demonstrated, the pattern that addresses each, and the
one failure mode you could **not** address in application code alone (state what you would buy
or build instead).

## Expected results

| Check | Expected |
|---|---|
| Stale read table | 4 rows; follower read stale; `R=2` fresh |
| Quorum table | `(5,2,2)` and `(3,1,1)` marked as unsafe with consequences |
| Crash test | broken version applies effect twice; fixed version exactly once |
| Fencing | stale write rejected; B's value present |
| Report | three modes, one unsolvable-in-app case |

## Testing instructions

```bash
pytest -q tests/test_quorum.py tests/test_idempotency.py tests/test_fencing.py
```

Every test must be deterministic: inject the clock, seed any randomness, and never rely on
`time.sleep`. A flaky distributed-systems test teaches the wrong lesson.

## Deliverables

`src/` with the store, handler and lock service; `tests/` with the three required test files;
`report.md` for Task 5.

## Assessment criteria

| Criterion | Marks |
|---|---|
| Stale read demonstrated and explained | 2 |
| Quorum table correct with practical consequences | 2 |
| Idempotency fix is transactional, not cosmetic; both tests present | 3 |
| Fencing enforced at storage, not by the client | 2 |
| Report honest about what code cannot fix | 1 |

## Extension activities

1. Add read repair: on a quorum read, write the newest value back to stale replicas. Measure
   how many reads it takes to converge.
2. Model clock skew and show why ordering by timestamp is unsafe; then use a Lamport counter.
3. Add a timeout-based failure detector and show a false positive under load.
