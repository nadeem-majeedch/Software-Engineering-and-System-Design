# CI Concurrency Fix — Validation

**Change under test:** `projects/capstone/app.py` (materialised reads, per-operation
critical sections) and `tests/test_capstone.py` (new regression tests, 41-byte test-only
HMAC key). Root cause and code changes: `reports/CI_CONCURRENCY_FAILURE_INVESTIGATION.md`.
**Baseline (unchanged):** `reports/CI_CONCURRENCY_50_RUN_ANALYSIS.md` — 39/50 Linux runs.

## 1. Environments

| | Windows (developer machine) | WSL2 Ubuntu (CI-equivalent) |
| --- | --- | --- |
| Python | 3.14.7 | 3.12.3 |
| SQLite | 3.50.4 | 3.45.1 |
| FastAPI | 0.165.1 | 0.165.1 |
| Interpreter | `.venv/Scripts/python.exe` | `/tmp/se2-venv/bin/python` |
| Working dir | `D:\Software-Engineering-and-System-Design` | `/mnt/d/Software-Engineering-and-System-Design` |

The CI job (`validate-course.yml`) runs ubuntu-latest with Python 3.12, so the WSL result
is the closer match; both are reported.

## 2. Concurrency — 20 consecutive runs

Selector `-k concurrent_enrolment_cannot_exceed_capacity` selects only the original CI
test; `-k concurrent_enrolment_returns_two_successes` selects the new exact-count test.
Each run used `-p no:cacheprovider`, so nothing carried over between runs.

| Platform | Test | Runs | Pass | Fail | 404s |
| --- | --- | ---: | ---: | ---: | ---: |
| Linux 3.12 | `test_concurrent_enrolment_cannot_exceed_capacity` (original) | 20 | **20** | 0 | 0 |
| Linux 3.12 | `test_concurrent_enrolment_returns_two_successes_and_six_conflicts` | 20 | **20** | 0 | 0 |
| **Linux 3.12 total** | both, 40 races of 8 threads | **40** | **40** | **0** | **0** |
| Windows 3.14 | both (`-k concurrent`), per run | 20 | **20** | 0 | 0 |

Before the fix the same Linux environment failed **11 of 50** runs (~22%). Across the 40
post-fix Linux races every run produced exactly two `201` responses and six `409`
responses, and every run's assertion that the section holds exactly two active enrolments
passed. No run produced a `404`, a `5xx`, or a wrong response count.

## 3. Functional and repository checks

| # | Check | Windows 3.14 | Linux 3.12 |
| --- | --- | --- | --- |
| 1 | Concurrency test ×20 | 20/20 pass | 20/20 pass (original) + 20/20 (new) |
| 2 | `pytest tests/test_capstone.py` | **25 passed** | **25 passed** (2.78 s) |
| 3 | `python -m pytest` (full suite) | **111 passed** (7.95 s) | **111 passed** (10.18 s) |
| 4 | `python tools/validate_course.py` | 27 checks, **27 passed, 0 failed — PASS** | 27/27 **PASS** |
| 5 | `python tools/build_notebooks.py --check` | **All 13 notebooks match their sources** | **All 13 notebooks match their sources** |
| 6 | `python -m mkdocs build --strict` | built, rc 0 (1.63 s) | built, rc 0 (1.86 s) |

Notes on the counts:

- `pytest.ini` sets `addopts = -q`; the reported figures were taken with
  `-o addopts=""` so the summary line is visible rather than double-quieted.
- `tests/test_capstone.py` went from 17 to **25 tests** (+8 regression tests).
- The full suite went from **103 passed** (Phase 7 baseline) to **111 passed**.
- The PyJWT `InsecureKeyLengthWarning` is gone: the capstone module run and the full run
  emit no warnings summary at all. (`-W error` cannot be used repo-wide because Starlette
  raises an unrelated `StarletteDeprecationWarning` about `httpx2` at import time; that
  was confirmed to be pre-existing and unrelated, and is filtered in `pytest.ini`.)
- Notebook execution (`tools/run_notebooks.py`) was not re-run: no notebook source or
  generated notebook changed, and the consistency check confirms the 13 checked-in
  notebooks still match their sources.

## 4. Requirement traceability

| Requirement | Evidence |
| --- | --- |
| Safe result materialisation under concurrent connection access | `test_execute_returns_materialised_rows_not_a_live_cursor` — asserts the returned object is not a `sqlite3.Cursor`, then commits an insert/delete from another thread before reading, and still gets the row |
| Section lookup during concurrent student registration | `test_section_lookup_survives_concurrent_registration` — 3 registering threads + 3 enrol threads, 12/12 enrolments, zero 404s |
| Capacity enforcement with eight concurrent requests | Original `test_concurrent_enrolment_cannot_exceed_capacity` (unchanged) + `test_concurrent_enrolment_returns_two_successes_and_six_conflicts` |
| Exactly two `201` and six `409` | Sorted status list asserted to equal `[201, 201, 409, 409, 409, 409, 409, 409]`, six problem bodies all `conflict` / `"section is full"`, exactly 2 rows |
| Atomicity of registration | `test_duplicate_registration_rolls_back_and_leaves_no_open_transaction` |
| Atomicity of dropping | `test_failed_drop_keeps_the_enrolment_and_leaves_no_open_transaction` |
| Atomicity of grading | `test_rejected_grade_writes_neither_grade_nor_audit`, `test_grade_and_its_audit_row_commit_together` |
| Correct rollback after database exceptions | `test_unit_of_work_rolls_back_on_exception` (deliberate `Conflict` after a write → row absent, `in_transaction` false) |
| Existing transcript and GPA behaviour | Existing `test_gpa_is_credit_weighted` (7 cases), `test_graded_course_survives_a_drop`, `test_ungraded_dropped_enrolment_is_not_on_the_transcript`, `test_withdrawn_enrolment_cannot_be_graded` — all unchanged and passing in the 25 |
| JWT behaviour unchanged | `test_expired_and_forged_tokens_are_rejected` — expired, forged (now 41-byte key), `alg:none`, and missing header all still 401 |

## 5. Limitations

- **No GitHub Actions run.** Nothing was committed, pushed, dispatched or published, and
  no repository settings were touched, so this report **does not** claim the workflow
  passes. It claims that the same code passes on a Linux/Python 3.12 environment that
  reproduced the failure at ~22% before the change.
- **20/20 is strong evidence, not a proof of absence.** The structural argument is carried
  by the deterministic materialisation test (a real commit between statement and read no
  longer changes the result), which is why the count is not the only evidence offered.
- **The minimal two-thread reproducer was never obtained.** On CPython 3.12.3 / SQLite
  3.45.1, three families of attempts failed to produce the lost read deterministically; the
  driver-level explanation is an inference from a one-to-one correlation. The fix removes
  the window regardless, so it does not rely on that inference being exact.
- **Windows vs Linux remains confounded** with Python 3.14 vs 3.12 and SQLite 3.50.4 vs
  3.45.1. Both now pass; the pre-fix difference was not isolated further.
- **`-W error` is not runnable repo-wide** because of the pre-existing Starlette
  deprecation at `TestClient` import. The PyJWT warning was verified gone by the absence of
  any warnings summary in the capstone and full runs, not by promoting warnings to errors.
- **Write throughput is serialised** by the single in-memory connection. This is inherent
  to the fixture's `check_same_thread=False` design, and the scrypt hash was moved outside
  the critical section to avoid lengthening the hold.

## 6. Verdict

**PASS WITH WARNINGS.**

All fixes are implemented and all requested checks pass on both platforms: the concurrency
 test 20 times on Linux 3.12 (40/40 races including the new exact-count test), the capstone
module (25 passed), the full suite (111 passed), the course validator (27/27 PASS), the
notebook consistency check (13/13 match) and `mkdocs build --strict` (rc 0). Capacity
enforcement, foreign keys and API contracts are unchanged, no assertion was weakened, and
the failure mode seen in CI did not recur in any post-fix run.

The warnings are the two limits that cannot be closed from this machine: no actual
workflow run was performed, so CI passing remains unverified rather than claimed, and the
original driver-level mechanism is documented as an inference rather than a minimal
reproducer.

