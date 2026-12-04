# 50-Run Linux Analysis — `test_concurrent_enrolment_cannot_exceed_capacity`

**Status:** diagnosis complete, **no application code changed**. Fixes are proposed in
§9 and await approval.
**Scope:** `tests/test_capstone.py::test_concurrent_enrolment_cannot_exceed_capacity`
against `projects/capstone/app.py`.
**Question:** is the 404 seen in the GitHub Actions run reproducible, and what causes it?

---

## 1. Headline

The failure is **real and reproducible on Linux + Python 3.12**, not a flake in the test
harness or a scheduling accident of the runner:

- 50 consecutive Linux runs: **39 passed, 11 failed (22%)**. Two earlier 40-run loops
  failed 9/40 (22.5%) and 13/40 (32.5%) — the same order of magnitude.
- The failing status is **always a 404**, and a 404 only ever **replaces a 409**. The
  test never sees a 5xx, a 403, a 422, or a wrong number of responses.
- **Capacity was never exceeded.** In every instrumented run `statuses.count(201) == 2`.
  The SQL-side capacity guard works exactly as designed.
- Root cause: `_LockedConnection.execute()` returns a live `sqlite3.Cursor` and releases
  `DB_LOCK` *before* `.fetchone()` is called. The `SELECT * FROM section` in `enrol` is
  therefore read outside the lock, on the one connection all eight threads share, so a
  concurrent `COMMIT`/`ROLLBACK` can make the pending read return `None`. `enrol` maps
  `None` to `NotFound("section … not found")` → 404.
- Secondary defect of the same kind: `register`, `drop` and `grade` are not atomic —
  their statements and their `commit()` are separate lock acquisitions, so another
  thread can commit or roll back in the middle of a unit of work.

---

## 2. How the runs were made

| Item | Value |
| --- | --- |
| Host | WSL2 Ubuntu on the same Windows machine |
| Python | CPython **3.12.3** (matches `validate-course.yml`) |
| SQLite | **3.45.1** |
| FastAPI / Starlette | 0.165.1 / 1.10.0 |
| Command | `pytest tests/test_capstone.py -k concurrent -p no:cacheprovider` in a loop |
| Working dir | `/mnt/d/Software-Engineering-and-System-Design`, `PYTHONPATH=.` |

`-p no:cacheprovider` and `-k concurrent` mean each run executes only this test, so test
isolation between cases in the module is not a factor: the 404 arises inside the single
test, among its own eight threads.

---

## 3. Results

### 3.1 Pass rate

| Loop | Runs | Passed | Failed | Failure rate |
| --- | ---: | ---: | ---: | ---: |
| Loop A | 40 | 31 | 9 | 22.5% |
| Loop B | 40 | 27 | 13 | 32.5% |
| **Loop C (this analysis)** | **50** | **39** | **11** | **22%** |

Failure signature is always the first assertion, at `tests/test_capstone.py:93`:

```
AssertionError: [201, 201, 409, 409, 404, 409, 409, 409]
```

### 3.2 Status combinations (30 instrumented runs)

| Combination | Runs |
| --- | ---: |
| `201, 201, 409, 409, 409, 409, 409, 409` | 24 |
| `201, 201, 409, 409, 409, 404, 409, 409` | 5 |
| `201, 201, 409, 409, 404, 404, 409, 409` | 1 |

Facts that fall out of this table:

- **Always exactly 8 responses** — no dropped requests, no retries, no timeouts.
- **Always exactly 2 × 201** — the capacity invariant holds in every single run,
  including the failures.
- **404 only ever substitutes for 409.** No run contains a 404 alongside an extra 201.
  The request that should have been told *"section is full"* is told *"section not
  found"* instead. Nothing about the seat accounting goes wrong.

### 3.3 The failing request

For one captured 404 the request/response pair was recorded:

| Observation | Value |
| --- | --- |
| The student's own registration | **201** — the account was created successfully |
| Subject | well-formed, e.g. `S-84d520ba` |
| `SELECT COUNT(*) FROM account WHERE subject = ?` afterwards | **1** — the account still exists |
| The enrol response | `404`, `application/problem+json` |
| Response body `detail` | `section RACE-A not found` |
| Response body `type` | `https://api.example.edu/problems/notfound` |
| Response body `instance` | `/api/v1/sections/RACE-A/enrolments` |

So a fully registered, authenticated student asked to enrol in a section that the fixture
had just created, and the application decided the section did not exist.

---

## 4. Every path that can produce a 404 here

| # | Source | Body format | Can it fire in this test? |
| --- | --- | --- | --- |
| 1 | Starlette router, no matching route | `{"detail": "Not Found"}` | No — the route exists; the instance is `/api/v1/sections/{id}/enrolments` |
| 2 | FastAPI `HTTPException(404)` | `{"detail": …}` | Not raised anywhere in the app |
| 3 | **`enrol` → `NotFound(f"section {section_id} not found")`** | our `problem+json` with `type`/`title`/`status`/`detail`/`instance` | **Yes — this is the only match** |
| 4 | `drop` → `NotFound(f"enrolment … not found")` | our `problem+json` | Not exercised by this test |
| 5 | `grade` → `NotFound(f"enrolment … not found")` | our `problem+json` | Not exercised by this test |

The body format and the exact `detail` text in §3.3 identify path 3 unambiguously. It is
reached from exactly one expression:

```python
section = DB.execute("SELECT * FROM section WHERE section_id = ?", (section_id,)).fetchone()
if section is None:
    raise NotFound(f"section {section_id} not found")
```

`section is None` for `RACE-A`, a row the test inserted synchronously before starting any
thread. The row was there. The read did not see it.

---

## 5. The mechanism, in the code

```python
DB_LOCK = threading.RLock()

class _LockedConnection:
    def __init__(self, conn: sqlite3.Connection) -> None:
        self._conn = conn

    def execute(self, sql: str, params: tuple = ()) -> sqlite3.Cursor:
        with DB_LOCK:
            return self._conn.execute(sql, params)      # lock released here

    def commit(self) -> None:
        with DB_LOCK:
            self._conn.commit()

    def rollback(self) -> None:
        with DB_LOCK:
            self._conn.rollback()
```

The lock is released when `execute()` **returns the cursor**, not when the statement's
rows have been read. `sqlite3.Cursor.fetchone()` is a second, later call on that cursor,
and it runs with **no lock held**. The connection is a single `sqlite3.connect(":memory:",
check_same_thread=False)` shared by every request thread, carrying one implicit
transaction.

`enrol` is precisely a `execute` … `fetchone` pair on that unprotected boundary:

```python
@app.post("/api/v1/sections/{section_id}/enrolments", status_code=201)
def enrol(section_id: str, who: dict = Depends(current_user)) -> dict:
    if who["role"] != "student":
        raise PermissionDenied("only students may enrol themselves")
    section = DB.execute("SELECT * FROM section WHERE section_id = ?", (section_id,)).fetchone()
    ...
```

Between those two calls, a second thread runs `register()` → `INSERT INTO account …`
→ `DB.commit()`. That commit is a transaction boundary on the *same* connection, and the
in-flight read is no longer valid, so the pending `fetchone()` returns `None`.

The comment above `DB_LOCK` already frames the lock as "a workaround for a driver
limitation, not the mechanism that prevents overselling". That framing is why the lock is
per-call: it correctly serialises individual driver calls. It does not serialise a
*call pair*, which is what a read needs in order to be meaningful.

Why the race window is open at the very moment `enrol` runs: every one of the eight
threads begins with `new_student()`, i.e. `POST /auth/register` → `INSERT` + `COMMIT`.
Seven `COMMIT`s land while the other threads are between `execute` and `fetchone`.

---

## 6. In-situ instrumented evidence

A probe wrapper (outside the repo, in the temp folder) replaced `cap.DB` with a shim
that logged, for every statement: the SQL, then for the section lookup the
`fetchone()` result, plus `COMMIT`/`ROLLBACK`, `in_transaction`, and a **fresh**
`SELECT COUNT(*) FROM section WHERE section_id='RACE-A'` taken right after the lookup.

```
... SELECT * FROM section WHERE section_id = ? ... -> False in_tx=True fresh_count=1
```

Reading it: the enrol lookup returned a *falsy row* (`False` stands for `None` here), a
transaction was open (`in_tx=True`), and a **fresh** count on the same connection found
**1** matching section. The data was never missing — only the already-open cursor lost it.

Whole-run tallies from the instrumented session:

| Metric | Count |
| --- | ---: |
| Section-lookup calls | 236 |
| Lookups returning `None` | **9** |
| HTTP 404 responses | **9** |

The correspondence is **one to one**: every `None` became exactly one 404, and no 404
came from anywhere else. This is the finding that rules out the alternatives — it is not
SQLite failing to store the row, not a cross-thread visibility rule, not the capacity SQL,
not the `IntegrityError` path, and not a router miss.

---

## 7. Why it is worse here than on the developer machine

The same test on Windows (Python 3.14, the SQLite bundled with that CPython) mostly
passes; on Linux/Python 3.12 it fails roughly one run in four or five. Two variables move
together and I did not separate them:

- **Python version** — 3.14 vs 3.12, and with it a different bundled SQLite build.
- **Scheduling granularity** — how often the OS interleaves the eight threads between a
  statement and its fetch.

Both change how often a commit falls inside the `execute` → `fetchone` window. The failure
rate is therefore a property of the platform mixture, but the **defect is platform
independent**: the window exists on every platform, and no amount of reruns closes it.

---

## 8. Latent paths with the same defect

Everything that fetches rows outside the lock, or that performs a multi-statement unit of
work across separate lock acquisitions, is exposed. None of them fail in this test today;
all of them are the same bug.

| Function | Hazard |
| --- | --- |
| `enrol` | **Active failure.** `execute(...).fetchone()` for `section`, unlocked. |
| `active_count` / `active_for_student` | `fetchone()` outside the lock. A lost read yields `None`, then `None[0]` raises `TypeError` → 500. Also called by `_insert_enrolment` and the assertions in the test. |
| `sections()` | Iterates a cursor and calls `active_count` inside the loop — both unlocked. |
| `login` | `execute(...).fetchone()` for the account, unlocked → spurious 401 or 500. |
| `register` | `INSERT` then `commit()` as two critical sections: another thread can commit/roll back between them, so a registration can be committed by the wrong unit of work, or a `Conflict` rollback can discard someone else's insert. |
| `drop` | `SELECT` … `UPDATE` … `commit()` across three critical sections: a concurrent drop/grade can interleave and the ownership check can be stale. |
| `grade` | Four statements plus `commit()`, all with gaps; the "is it still active" check can be satisfied by a state another thread has already changed. |
| `_insert_enrolment` | **Safe today** — the whole conditional `INSERT` and its `commit()`/`rollback()` run inside `with DB_LOCK:` in `enrol`. This is why capacity is never oversold even when the 404 fires. |

That last row is the important asymmetry: the *write* was made atomic in Phase 7, and the
read in front of it was not.

---

## 9. Proposed correction (not applied)

Three changes, all in application/test code, none of them weakening the test.

### Fix 1 — make reads atomic with the lock (root cause)

Return a materialised result instead of a live cursor, so the rows are read while the lock
is still held:

```python
class _Result:
    """Rows already fetched, so a later read cannot observe another thread's commit."""

    __slots__ = ("rows", "rowcount")

    def __init__(self, rows: list[sqlite3.Row], rowcount: int) -> None:
        self.rows = rows
        self.rowcount = rowcount

    def fetchone(self) -> sqlite3.Row | None:
        return self.rows[0] if self.rows else None

    def fetchall(self) -> list[sqlite3.Row]:
        return list(self.rows)

    def __iter__(self):
        return iter(self.rows)


class _LockedConnection:
    def execute(self, sql: str, params: tuple = ()) -> _Result:
        with DB_LOCK:
            cursor = self._conn.execute(sql, params)
            return _Result(cursor.fetchall(), cursor.rowcount)
```

Every existing call site uses only `fetchone()`, `fetchall()`, iteration and `rowcount`
(verified across `app.py`), so the signature change is source-compatible in this module.
After this, a `COMMIT`/`ROLLBACK` in another thread cannot affect a read that has already
completed — the class of bug is removed structurally, not made rarer.

### Fix 2 — make each unit of work atomic

Wrap the bodies of `register`, `drop` and `grade` in `with DB_LOCK:`, so the statements,
the commit and the rollback of one logical operation are one critical section. `DB_LOCK`
is an `RLock`, so the nested `DB.execute`/`DB.commit` calls inside re-enter safely and no
other change is needed.

### Fix 3 — the PyJWT warning (test-only, unrelated to the 404)

`tests/test_capstone.py:153` signs the forged token with `"not-the-signing-key"`, which is
19 bytes; PyJWT warns that an HMAC key below 32 bytes is insecure
(`InsecureKeyLengthWarning`). Replace it with a 41-byte **test-only** literal:

```python
FORGED_KEY = "forged-test-key-that-is-not-the-signing-key"   # 41 bytes, test fixture only
```

Deterministic, local, contains no production secret, and the token is still signed with the
wrong key, so expired / forged / `alg:none` / missing-header behaviour stays exactly as it
is (all four still 401).

### Regression coverage added with the fix

A deterministic test for the lost read itself, so the fix cannot regress without the
concurrency test having to win a race: open a result via `DB.execute`, `COMMIT` from a
second thread, then assert the already-materialised result still returns the row. Plus a
test that two statements interleaved between `register`'s insert and its commit cannot be
split.

### Explicitly unchanged

The assertion (`count(201) == 2`, `all(code in (201, 409))`, `active_count == 2`), the
eight genuinely concurrent threads, the requirement of exactly 2 × 201 and 6 × 409, the
conditional `INSERT … SELECT` capacity guard, `PRAGMA foreign_keys = ON`, the absence of
sleeps, and the single-test, non-serialised execution.

---

## 10. Honest limits of this analysis

- **No minimal deterministic reproducer.** I attempted three families of two-thread
  reproducers on CPython 3.12.3 / SQLite 3.45.1 — (T) commit and rollback from a second
  thread between execute and fetch; (U) a `SELECT` that joins another thread's open
  transaction that is then rolled back or committed; (V) re-executing the identical SQL
  from the same or another thread. None produced `None`. The C-level sentence "the commit
  invalidates the in-flight statement" is therefore **inferred** from the one-to-one
  correspondence in §6 and from the structure of the lock, not demonstrated by a minimal
  case. Fix 1 removes the dependency on that explanation: after it, no read is pending
  across a lock release, whatever the driver does internally.
- **Windows-vs-Linux difference is confounded** with Python 3.14 vs 3.12 and the differing
  bundled SQLite builds (§7).
- **No GitHub Actions run was performed.** No workflow was triggered from here (pushing is
  out of scope for this task), so I cannot claim CI now passes. What is established is that
  the CI job's environment class (ubuntu-latest, Python 3.12) reproduces this failure at
  ~22%, and that the failing signature matches the observed Actions failure.

---

## 11. Recommended next action

1. Approve Fixes 1–3.
2. Apply them with the lost-read regression test, leaving the concurrency test untouched.
3. Verify: concurrency test ×20 (assert exactly 2 enrolments **per run**, not just on
   average), capstone module, full `pytest`, the 27-check validator,
   `build_notebooks.py --check`, `mkdocs build --strict` — on Windows and on WSL Linux
   3.12.
4. Then write `reports/CI_CONCURRENCY_FAILURE_INVESTIGATION.md` with the before/after
   evidence. A real Actions run remains the only way to state that CI passes.

---

## 12. Verdict

The CI failure is **not** SQLite being unreliable and **not** over-selling. It is a
correctness bug in the connection wrapper: `_LockedConnection.execute()` hands back a live
cursor and drops the lock, so the section lookup at the top of `enrol` can be invalidated
by any other thread's commit on the shared connection. The row is there; the read loses it;
the code reports 404. Capacity stays correct throughout (always exactly 2 × 201), which is
why the symptom looks like a mystery 404 next to a 409 it should have been.

Same-family gaps in `register`, `drop`, `grade` and every helper that calls
`fetchone()` outside the lock carry the identical risk; Fixes 1–2 close all of them at once
and keep the test exactly as strict as it is.
