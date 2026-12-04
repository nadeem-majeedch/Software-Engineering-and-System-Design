# Phase 7 Remediation Log

Every entry below is a defect found by the Phase 7 audit, not by the implementation phase. For
each: what was wrong, how it was proved, the smallest fix, the files touched, and the check that
now guards it. Backups of every file before editing are outside the repository
(`%TEMP%/seaudit-backup/`); nothing was committed, pushed or deployed.

Severity: **Critical** (security/data loss), **High** (major functional or educational defect),
**Medium** (incomplete functionality, significant usability), **Low** (documentation or cosmetic).

## Summary

| # | Defect | Severity | Status |
|---|---|---|---|
| 1 | Capacity could be exceeded by concurrent enrolments | High | Fixed, regression test |
| 2 | One SQLite connection shared across request threads (`InterfaceError`) | High | Fixed, regression test |
| 3 | SE04 crashed on Python 3.12 (bogus type annotation) | High | Fixed, re-verified on Linux |
| 4 | Empty "Introduction" section in ten notebooks | High | Fixed, rebuilt, re-scanned |
| 5 | Graded courses disappeared from the transcript after a drop | Medium | Fixed, regression test |
| 6 | Course stylesheet returned 404 on every site page | Medium | Fixed, verified in browser |
| 7 | ADR-002 claimed a transaction the code did not implement | Medium | Fixed (amendment) |
| 8 | Withdrawn enrolments could still be graded | Medium | Fixed, regression test |
| 9 | Foreign keys declared but not enforced; no unique subject; no CHECKs | Medium | Fixed, regression test |
| 10 | SE05 taught the wrong fix for a capacity race | Medium | Fixed |
| 11 | README data model named tables that do not exist; ADR-001 layering absent | Low | Fixed |
| 12 | Token error detail echoed the underlying JWT exception | Low | Accepted, documented |

---

## 1. Capacity could be exceeded by concurrent enrolments — High

**Evidence.** Independent probe, 6 threads enrolling into `CS201-A` (capacity 2):
`3 of 6 concurrent requests got 201`, final active count 3. `ADR-002` stated that "the capacity
check and the insert run in the same transaction" and that the result is "correct under
concurrent writers".

**Cause.** `enrol` read `active_count()`, compared with `section["capacity"]` in Python, then
inserted — separate statements in autocommit mode, so two requests could both observe a free
seat.

**Fix.** One conditional statement; the row count distinguishes success from refusal.

```sql
INSERT INTO enrolment (enrolment_id, student_id, section_id, status, created_at)
SELECT ?, ?, ?, 'active', ?
WHERE (SELECT COUNT(*) FROM enrolment WHERE section_id = ? AND status = 'active')
      < (SELECT capacity FROM section WHERE section_id = ?)
  AND (SELECT COUNT(*) FROM enrolment WHERE student_id = ? AND status = 'active') < ?
```

**Files.** `projects/capstone/app.py`; `projects/capstone/docs/adr/ADR-002-capacity-in-database.md`
(amendment section).

**Verified after.** Same probe: `2 of 6` accepted, final count 2, rest 409.
**Guard.** `tests/test_capstone.py::test_concurrent_enrolment_cannot_exceed_capacity`.

## 2. One connection shared across request threads — High

**Evidence.** The new concurrency test (8 threads) raised
`sqlite3.InterfaceError: bad parameter or other API misuse` from the endpoint.

**Cause.** `sqlite3.connect(..., check_same_thread=False)` was created once at import and used
from FastAPI's thread pool. `check_same_thread=False` disables the guard; it does not make the
connection thread-safe.

**Fix.** A `DB_LOCK = threading.RLock()` and a `_LockedConnection` proxy that serialises
`execute`, `executescript`, `commit`, `rollback`; the enrol critical section holds the lock.

**Why not per-request connections.** The reference uses an in-memory database, so a second
connection has its own empty schema. A shared-cache URI was measured and rejected: 16 concurrent
inserts produced 3 `database table is locked` errors. A file-backed database would work but
breaks the recorded `DEMO.md` (a second run would find the demo user already registered) and the
"no files" promise of the kit.

**Honesty note.** This lock is a workaround for a driver limitation, not the mechanism that
prevents overselling — remove it and the conditional insert still holds. ADR-002 says so
explicitly.

**Guard.** Same test; `demo.py` still runs end to end.

## 3. SE04 crashed on Python 3.12 — High

**Evidence.** `run_notebooks.py` under WSL Ubuntu (Python 3.12.3):
`NameError: name 'Decimal_rate' is not defined`, 12/13 PASS.

**Cause.** `def regional_tax(rate: Decimal_rate)` — a typo'd annotation (meant `Decimal`),
silenced with `# type: ignore[name-defined]`. Python 3.12 evaluates annotations at definition
time. The development machine runs 3.14, where PEP 649 defers them, so the cell passed there.
The repository's CI targets 3.12, so every student on the supported version would hit this.

**Fix.** `rate: D`. **Files.** `tools/notebook_sources/SE04_Design_Patterns.py`, regenerated
`notebooks/SE04_Design_Patterns.ipynb`.

**Verified after.** PASS on Windows (3.14) **and** Linux (3.12).

## 4. Empty "Introduction" in ten notebooks — High

**Evidence.** A scan for a `## 1. Introduction` heading whose body is empty reported
`EMPTY section 1` for SE02–SE11. SE03, for example, reads:

```text
## 1. Introduction
#
## 2. Learning Objectives
```

**Cause.** The heading was added in an earlier normalisation pass to satisfy the 18-section rule;
the module preamble sits *above* it, so the section itself never received a body. The validator
and the structural tests only look for headings, so both passed.

**Fix.** Module-specific introduction text (2 paragraphs each, 10 modules), inserted with a
CRLF-preserving script; notebooks regenerated.

**Files.** `tools/notebook_sources/SE02…SE11*.py`, the ten corresponding `.ipynb` files.

**Verified after.** Re-scan reports no empty section; `build_notebooks.py --check` passes;
notebooks execute on both platforms.

## 5. Graded courses disappeared from the transcript — Medium

**Evidence.** Grade a course `A`, read the transcript (`gpa: 4.00`), drop the enrolment, read
again: `courses: [], gpa: 0.00`. A completed course vanished from the student's record.

**Cause.** The transcript query filtered `e.status = 'active'`.

**Fix.** Drop the status filter; the inner join to `grade` still excludes ungraded dropped rows,
so only *completed* work persists.

**Guard.** `test_graded_course_survives_a_drop`,
`test_ungraded_dropped_enrolment_is_not_on_the_transcript`.

## 6. Stylesheet 404 on every page — Medium

**Evidence.** Browser network log on the served site:
`GET /assets/css/extra.css → 404 (Stylesheet)` on every page; the built HTML links it.

**Cause.** `mkdocs.yml` declares `extra_css: assets/css/extra.css`, but the file lived in
`site/assets/css/`, outside `docs_dir`. MkDocs copies only `docs_dir`, so the link was never
satisfiable. `mkdocs build --strict` does not warn about a missing `extra_css`.

**Fix.** Moved to `docs/assets/css/extra.css`, removed the dead `site/assets/` tree, updated
`site/README.md` to state the rule.

**Verified after.** `GET /assets/css/extra.css → 200`; table and Mermaid styling applies.

## 7. ADR-002 described transactions the code did not use — Medium

**Evidence.** Read against defect 1: the ADR's decision and positive consequences did not match
`app.py`.

**Fix.** Status line annotated, plus an "Amendment (2026-12-04, Phase 7 audit)" section stating
what the audit found, the corrected SQL, why the reference also takes a lock, and the regression
test that pins the behaviour. The original text is preserved so the mistake remains teachable.

## 8. Withdrawn enrolments could be graded — Medium

**Evidence.** `POST /enrolments/{id}/grade` returned `200` after the enrolment was dropped.

**Fix.** The handler reads `status` and returns 409 for a non-active enrolment. Grades on
withdrawn enrolments are history, not editable state.
**Guard.** `test_withdrawn_enrolment_cannot_be_graded`.

## 9. Schema constraints not enforced — Medium

**Evidence.** `PRAGMA foreign_keys → 0`; `account.subject` had no unique constraint; `section`
had no CHECK on `capacity`/`credits`. An enrolment could reference a non-existent student and a
section could be created with capacity −1.

**Fix.** `PRAGMA foreign_keys = ON` per connection; `subject TEXT NOT NULL UNIQUE`;
`CHECK (credits > 0)`, `CHECK (capacity > 0)`, `CHECK (status IN ('active','dropped'))`,
`CHECK (letter IN ('A','B','C','D','F'))`; `enrolment.student_id REFERENCES account(subject)`;
`grade_audit.enrolment_id REFERENCES enrolment(enrolment_id)`.

**Guard.** `test_foreign_keys_are_enforced_and_subjects_are_unique`.

## 10. SE05 taught the wrong fix for a capacity race — Medium

**Evidence.** Section 6.4: "Module 12 discusses the fix — a unique constraint plus retry, not a
bigger lock." A unique constraint prevents *duplicates*; it does nothing about *capacity*.

**Fix.** Text now separates the two: unique constraint for duplicates, one atomic
check-and-insert for capacity, pointing at ADR-002.
**Files.** `tools/notebook_sources/SE05_UML_and_Software_Modeling.py` (+ regenerated notebook).

## 11. Documentation did not match the implementation — Low

- README §4 described a `student` table with `student_id` PK; the schema has `account` with
  `email` PK and a `subject` column. Table corrected.
- ADR-001 described `domain/`, `repositories/`, `services/`, `api/` packages and claimed the
  domain has no FastAPI or SQL imports. `app.py` is one module. A scope note now states that the
  layering is the target for a submission and the reference is a single worked file.

## 12. Token error detail echoes the JWT exception — Low, accepted

`401` bodies contain `invalid token: Signature has expired`. This reveals *why* a token was
rejected, which is standard for many public APIs and useful in teaching, but it is information
leakage in a hardened system. Left as-is and recorded in
[KNOWN_LIMITATIONS.md](KNOWN_LIMITATIONS.md) rather than changed, because the notebook material
discusses exactly this response shape.

---

## Checks after remediation

| Check | Command | Result |
|---|---|---|
| Notebooks match sources | `python tools/build_notebooks.py --check` | PASS |
| All notebooks execute (Windows 3.14 / Linux 3.12) | `python tools/run_notebooks.py` | 13/13 / 13/13 |
| Test suite | `python -m pytest` | 103 passed |
| Repository validator | `python tools/validate_course.py` | 27/27 checks, PASS |
| Documentation | `python -m mkdocs build --strict` | PASS |
| Capstone demonstration | `python -m projects.capstone.demo` | matches `DEMO.md` |

## Not changed on purpose

- Notebook prose was not rewritten for style; only the empty section, the SE04 annotation and the
  SE05 sentence changed.
- No new modules, labs, quizzes or dependencies were added. `tests/test_capstone.py` was the only
  new file of substance, justified by four confirmed defects.
- Labelling, naming and the 18-section structure are untouched.
