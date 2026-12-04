# CI Concurrency Failure — Root Cause and Implementation

**Work item:** `test_concurrent_enrolment_cannot_exceed_capacity` failing in the
`validate-course` GitHub Actions workflow with a `404` among the enrolment statuses.
**Baseline evidence:** `reports/CI_CONCURRENCY_50_RUN_ANALYSIS.md` (unchanged; 39/50 runs
passing on Linux 3.12, 11 failing at ~22%).
**Files changed:** `projects/capstone/app.py`, `tests/test_capstone.py`. Nothing else.

---

## 1. Root cause

`_LockedConnection.execute()` returned the **live** `sqlite3.Cursor` and released
`DB_LOCK` as it returned. A sqlite3 cursor is stepped lazily, so the rows were read by a
later `fetchone()` call with **no lock held**, on the one connection all eight requests
share.

`enrol` reads the section exactly that way:

```python
section = DB.execute("SELECT * FROM section WHERE section_id = ?", (section_id,)).fetchone()
if section is None:
    raise NotFound(f"section {section_id} not found")
```

Every one of the eight client threads starts by registering a student
(`POST /auth/register` → `INSERT account` → `COMMIT`). Those commits are transaction
boundaries on the same connection, and one landing between the section `execute` and its
`fetchone` ended the pending statement: `fetchone()` returned `None` for a section that
existed, and `enrol` reported it as missing.

The instrumented evidence recorded in the 50-run analysis is what pins this down: across
the instrumented session the section lookup returned `None` **9 times** and the suite
produced **9 × 404** — a one-to-one correspondence — while a *fresh* `COUNT(*)` on the
same connection found the section present at that same moment.

Consequences that shaped the diagnosis:

- **Capacity was never violated.** `statuses.count(201) == 2` in every run, including the
  failures; the 404 always *replaced* a 409. The conditional `INSERT … SELECT` was, and
  still is, the mechanism that prevents overselling.
- The lock's own comment already described it as "a workaround for a driver limitation".
  It serialised individual driver **calls** correctly; it did not serialise a call **pair**,
  which is what a read needs.

The same pattern — read or write outside a single critical section — appeared in
`register`, `drop` and `grade`, where the statements and their `commit()` were separate
lock acquisitions. Those were latent rather than failing: another thread could commit or
roll back between them, so a unit of work could be published by the wrong caller or
discarded by a neighbour's rollback.

---

## 2. Implementation changes

### 2.1 `_Result` — reads are materialised inside the lock

`execute()` now fetches eagerly and returns a plain result object; no live cursor escapes
the lock.

```python
class _Result:
    """Rows already read from the connection, so no live cursor escapes the lock."""

    __slots__ = ("_rows", "rowcount")

    def __init__(self, rows: list[sqlite3.Row], rowcount: int) -> None:
        self._rows = rows
        self.rowcount = rowcount

    def fetchone(self) -> sqlite3.Row | None:
        return self._rows[0] if self._rows else None

    def fetchall(self) -> list[sqlite3.Row]:
        return list(self._rows)

    def __iter__(self) -> Iterator[sqlite3.Row]:
        return iter(self._rows)

    def __len__(self) -> int:
        return len(self._rows)


class _LockedConnection:
    def execute(self, sql: str, params: tuple = ()) -> _Result:
        with DB_LOCK:
            cursor = self._conn.execute(sql, params)
            # fetchall() steps the statement to completion first, so rowcount is final for
            # queries and for conditional DML (INSERT ... SELECT ... WHERE).
            return _Result(cursor.fetchall(), cursor.rowcount)

    def executescript(self, script: str) -> _Result:
        with DB_LOCK:
            cursor = self._conn.executescript(script)
            return _Result([], cursor.rowcount)
```

Call-site compatibility was checked, not assumed: the module uses only `fetchone()`,
`fetchall()`, iteration and `rowcount` (`grep` over `projects/capstone/` finds no
`fetchmany`, `lastrowid`, `description` or cursor reuse), so every call site keeps its
previous surface. `executescript` is materialised too, so no path returns a cursor.
`rowcount` is read **after** `fetchall()` has stepped the statement, which is what makes
the conditional `INSERT … SELECT` still report 0 rows correctly (verified directly: a
`… WHERE 0` insert returns `rowcount == 0`).

### 2.2 `_unit_of_work()` — one critical section per logical operation

```python
@contextmanager
def _unit_of_work() -> Iterator[None]:
    with DB_LOCK:
        try:
            yield
        except BaseException:
            DB.rollback()
            raise
        DB.commit()
```

- **Re-entrancy:** `DB_LOCK` is an `RLock`, and the `DB.execute`/`commit`/`rollback` calls
  inside the block re-enter it on the same thread, so nesting cannot deadlock.
- **No leaked transactions:** any exception — including the domain exceptions the
  endpoints raise deliberately — rolls back before propagating, so a half-finished
  transaction can never be committed or discarded by the *next* request.
- **Commit semantics preserved:** success commits once, at the end of the block, exactly
  where the endpoints used to call `DB.commit()`.

Applied to `register`, `_insert_enrolment`, `drop` and `grade`. `enrol` additionally holds
the lock across the section lookup and the insert, so the lookup and the write are one
critical section:

```python
with DB_LOCK:
    section = DB.execute("SELECT * FROM section WHERE section_id = ?",
                         (section_id,)).fetchone()
    if section is None:
        raise NotFound(f"section {section_id} not found")
    return _insert_enrolment(section_id, who, secrets.token_hex(6))
```

`sections()` reads its rows and the per-section counts under one lock so `enrolled` and
`seats_left` describe the same instant. `login` and the remaining helpers are single
statements and needed no change beyond materialisation.

### 2.3 Serialisation kept to what the connection requires

The connection is a single `sqlite3.connect(":memory:", check_same_thread=False)`, which
cannot be used by two threads at once. Holding the lock for a whole unit of work is the
same total serialisation that driver requirement already imposed, just applied at the
correct granularity. One deliberate adjustment keeps the hold time down:
`register` computes the scrypt hash **before** entering the critical section, because
hashing is pure CPU and touches no shared state (previously it ran inside the statement
argument list; moving it out shortens the lock hold rather than lengthening it).

### 2.4 Preserved invariants

| Invariant | Status |
| --- | --- |
| SQL-side capacity enforcement (`INSERT … SELECT … WHERE counts < capacity`) | Unchanged, still the only mechanism deciding seats |
| Enrolment limit `MAX_ACTIVE` inside the same statement | Unchanged |
| `PRAGMA foreign_keys = ON` | Unchanged; verified `1` at runtime |
| API response contracts and problem+json bodies | Unchanged (same codes, same `detail` strings) |
| Status codes: 201 / 409 / 403 / 404 | Unchanged mapping |
| Existing assertions | Not weakened or edited |
| Eight genuinely concurrent requests, 2 × 201 and 6 × 409 | Asserted in the original test and again in a new test |

### 2.5 Test-only JWT key

`tests/test_capstone.py` signed its forged token with `"not-the-signing-key"` — 19 bytes —
which makes PyJWT emit `InsecureKeyLengthWarning`. It is now a named 41-byte constant:

```python
FORGED_KEY = "forged-test-key-that-is-not-the-signing-key"
```

Deterministic, local, test-only, no production secret, and still the wrong key, so
expired / forged / `alg:none` / missing-header behaviour is exactly as before (all 401).

### 2.6 Deliberately untouched

`examples/fastapi/student_api/main.py` and `tools/notebook_sources/SE13_Capstone_Project.py`
are separate teaching artefacts with their own code; the defect was in the capstone app
only, and changing unrelated course content was out of scope.

---

## 3. Regression coverage added

| Test | What it pins |
| --- | --- |
| `test_execute_returns_materialised_rows_not_a_live_cursor` | `execute` returns a `_Result`, not a `sqlite3.Cursor`; a commit from another thread after the statement cannot change `fetchone`/`fetchall`/iteration |
| `test_unit_of_work_rolls_back_on_exception` | an exception inside a unit of work rolls back, leaves `in_transaction` false, and writes nothing |
| `test_duplicate_registration_rolls_back_and_leaves_no_open_transaction` | 409 on duplicate email, one account row, no open transaction, connection still usable |
| `test_failed_drop_keeps_the_enrolment_and_leaves_no_open_transaction` | a rejected (403) drop changes no row and leaves no transaction open |
| `test_rejected_grade_writes_neither_grade_nor_audit` | a rejected (409) grade writes neither the grade nor its audit row |
| `test_grade_and_its_audit_row_commit_together` | two grades commit grade + ordered audit trail atomically |
| `test_section_lookup_survives_concurrent_registration` | the exact CI scenario: 3 threads registering while 3 threads register-and-enrol; zero 404s, all 12 enrolments created |
| `test_concurrent_enrolment_returns_two_successes_and_six_conflicts` | eight concurrent requests → sorted statuses exactly `[201, 201, 409 ×6]`, all six bodies `conflict` with `"section is full"`, exactly 2 enrolment rows |

`DB.in_transaction` was added as a read-only property on `_LockedConnection` so these
tests can assert that no transaction is left open. The original
`test_concurrent_enrolment_cannot_exceed_capacity` and every existing transcript/GPA test
are unchanged.

---

## 4. Result

| Measure | Before | After |
| --- | ---: | ---: |
| Linux 3.12 concurrency runs passing (50-run baseline) | 39 / 50 | see validation report |
| Test count in `tests/test_capstone.py` | 17 | 25 |
| Full suite | 103 passed (Phase 7) | 111 passed |

Measured outcomes, counts and environments are in
`reports/CI_CONCURRENCY_FIX_VALIDATION.md`.

---

## 5. Remaining limitations

- **No GitHub Actions run.** Nothing was committed, pushed or dispatched, so this work
  cannot claim the workflow passes. What it establishes is local equivalence to the CI
  job's environment (ubuntu-style Linux, Python 3.12) and a green result there.
- **The historical mechanism was not reduced to a minimal two-thread reproducer.** Three
  families of attempts on CPython 3.12.3 / SQLite 3.45.1 failed to produce the `None` read
  deterministically, so the "commit ends the pending statement" sentence remains an
  inference from a one-to-one correlation. The fix does not depend on that explanation:
  after it, no read is pending across a lock release, and
  `test_execute_returns_materialised_rows_not_a_live_cursor` demonstrates the new
  behaviour with a real commit in between.
- **The Windows/Linux difference is still confounded** with Python 3.14 vs 3.12 and
  SQLite 3.50.4 vs 3.45.1; the fixed code passes on both, but the observations that
  motivated the OS comparison are unchanged.
- **Write throughput is serialised** by the single shared connection. That is inherent to
  `sqlite3.connect(":memory:", check_same_thread=False)`, not introduced here, but a
  production deployment would use a per-request connection or a real database rather than
  this teaching fixture.
