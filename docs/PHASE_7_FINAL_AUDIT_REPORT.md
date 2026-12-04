# Phase 7 — Independent Final Audit Report

**Repository:** `Software-Engineering-and-System-Design`
**Audit date:** 4 December 2026
**Auditor:** independent review of the completed course, instructed not to trust the previous
implementation report
**Verdict:** **PASS WITH WARNINGS — CONDITIONALLY READY**

Three genuinely blocking-class defects were found — one of which meant a notebook could not run on
the Python version the project itself targets — and all three are fixed and re-verified. What
remains unverified is not code: it is the parts of the delivery chain that need a GitHub repository
(workflows, Pages) and a classroom.

## 1. Executive summary

The repository is what it claims to be: 13 runnable modules, 13 labs plus 5 integrated labs, 26
assignments, 13 quizzes with separate keys, a final exam with a marking guide, a rubric and an
assessment matrix, 8 runnable examples, 4 PlantUML and 3 Mermaid diagram sources, 16 reference
pages, a five-file syllabus, a MkDocs site, two CI workflows, and a capstone kit with four ADRs.

Every executable claim in the previous report was reproduced. Four claims previously listed as
unverified — PlantUML rendering, Mermaid rendering, site appearance in a browser, cross-platform
execution — were verified in this audit, and three of the four produced findings.

Thirteen defects were confirmed. Eleven were corrected, one accepted and documented, and one
(diagram inaccuracies) recorded for an instructor to fix in one edit. The most serious:

1. **Capacity could be exceeded** — six concurrent enrolments into a section of capacity two
   produced three successes, contradicting ADR-002 and the brief's NFR-1.
2. **SE04 could not execute on Python 3.12** — a typo'd type annotation raised `NameError`; it
   passed only because the development machine runs 3.14, where annotations are lazily evaluated.
   CI pins 3.12, so every student would have hit it.
3. **Ten notebooks had an empty "Introduction" section** — heading present, no content. The
   validator and the tests check for headings, so both were blind to it.

The pattern is worth recording: the repository's automated checks verify *structure* thoroughly and
*behaviour* only where a test exists. Every defect above was invisible to the 27 validator checks
and to the 86 pre-existing tests.

## 2. Final verdict and its meaning

**PASS WITH WARNINGS — CONDITIONALLY READY.** Core functionality and educational quality are
verified; clearly documented, non-blocking limitations remain. It is not **PASS — PUBLICATION
READY** because two delivery-chain items (Actions execution, Pages) cannot be verified without
pushing the repository, which this audit was forbidden to do. It is not **FAIL** because nothing
found is unfixed or unknown.

Conditions for publication:

1. Push a branch, watch `validate-course.yml` complete once, fix environment-specific failures.
2. Enable Pages with GitHub Actions as the source, run `deploy-pages.yml`, open the URL: confirm
   the stylesheet loads and a Mermaid page renders in a normal browser.
3. Optionally render PlantUML in CI so site readers see the formal UML.

## 3. Repository integrity

| Item | Count / state | Check |
|---|---|---|
| Notebooks | 13, named as specified | `validate_course.py`, pytest |
| Labs / integrated labs | 13 / 5 | validator |
| Assignments | 13 files, 26 assignments | validator (two `## Assignment` headings each) |
| Quizzes / keys | 13 / 13 | validator |
| Reference docs | 16 + 4 reports (+ 7 this audit) | validator |
| Examples | 8 across 8 topic folders | validator + 27 tests |
| Diagrams | 4 PlantUML, 3 Mermaid, 1 index | validator + renders (§7) |
| Syllabus | 5 files | validator |
| CI | 2 workflows | present; not executed (§9) |
| Git state | **no commits; every file untracked** | `git status` |
| Secrets | none found (AWS/GitHub/Stripe/private-key/db-URL patterns) | validator + pytest |
| Empty files | none under 200 bytes | pytest |
| `.gitignore` | excludes `.venv/`, `site_build/`, caches, `tools/_*.out`, `.env*`, `*.pem` | reviewed |

**Unexpected files:** none in the tree. Temporary audit artefacts (JRE, PlantUML jar, Mermaid CLI,
probe scripts, backups) were deliberately kept outside the repository in the system temp directory.

**Duplicate / inconsistent naming:** none. Module numbers, lab numbers, quiz numbers and assignment
numbers align; `Enrolment` (not `Enrollment`) is used consistently in capstone code and diagrams.

**Notable integrity finding:** the repository has **no commits at all**. That is consistent with the
"do not commit" instruction, but it means there is no history to review and no baseline to diff
against. A reviewer sees 168 files with no provenance.

## 4. Educational quality

Full detail: [PHASE_7_EDUCATIONAL_QUALITY_AUDIT.md](PHASE_7_EDUCATIONAL_QUALITY_AUDIT.md).

Read: SE03 and SE05 in full; SE01, SE04, SE06–SE08, SE11 in their technical sections; the rest
selectively. Nothing read contradicted the syllabus, and several passages are better than the genre
standard:

- **DIP vs DI** is stated explicitly in SE03 (mechanism vs principle) — the exact confusion the
  brief asked me to look for.
- **LSP** is taught as a contract with precondition/postcondition tables and a silent-wrong-answer
  demonstration, not as a syntax rule.
- **CAP** is stated as a partition-time decision with PACELC, and "pick two" appears in the
  common-errors table as a *misreading*.
- **Patterns and principles carry their cost** in every section, with the rule of three against
  premature abstraction.
- **Microservices start from the cost**, not the benefits.

Defects found: empty introductions (10 modules, fixed), one conceptually wrong sentence in SE05
(fixed), an unrunnable SE04 (fixed), and a use-case diagram drawn as a flowchart without saying so
(unfixed, Low).

## 5. Capstone security

Full detail: [PHASE_7_SECURITY_AND_CAPSTONE_AUDIT.md](PHASE_7_SECURITY_AND_CAPSTONE_AUDIT.md).

Verified: scrypt with per-password salt and constant-time comparison; no plaintext; HS256 with the
algorithm pinned, expiry enforced, forged and `alg: none` tokens rejected; secret from the
environment; authorisation checked separately from authentication on every mutating endpoint; role
cannot be self-assigned (422); every grade change audited with actor, old and new value.

Fixed: capacity oversell, cross-thread connection misuse, transcript losing graded work, grading a
withdrawn enrolment, unenforced foreign keys, missing unique/CHECK constraints.

Accepted and documented: token error text echoes the JWT message; role changes are only visible at
token expiry; the signing secret is per-process unless `CAPSTONE_SECRET` is set (which also means
two uvicorn workers would not share tokens).

## 6. Database correctness

Primary keys, the partial unique index on active enrolments, and the grade/audit split are sound.
`PRAGMA foreign_keys` was off (fixed), `account.subject` was not unique (fixed), and no column had
a CHECK (fixed). Isolation relies on SQLite's serialised writes plus a conditional insert; ADR-002
now describes that honestly instead of claiming a transaction. GPA was recomputed by hand for eight
cases (credit-weighted, half-up, empty transcript) and matches.

## 7. Diagram rendering

Full detail: [PHASE_7_DIAGRAM_VERIFICATION.md](PHASE_7_DIAGRAM_VERIFICATION.md).

PlantUML: **4/4 rendered** with a portable JRE and `plantuml-1.2024.8.jar`; inspected; notation and
multiplicities correct. Mermaid: **3/3 sources and 7/7 inline documentation blocks rendered**.
Two Low inaccuracies recorded, not changed (sequence messages crossing the repository lifeline; the
audit modelled as hanging off `Grade` while its FK points at the enrolment).

## 8. Website visual verification

Full detail: [PHASE_7_WEBSITE_AND_CI_AUDIT.md](PHASE_7_WEBSITE_AND_CI_AUDIT.md).

Browsed the served site: home and `course/modules/`, dark palette, nav, TOC, tables, code blocks.
**789 internal links checked: 0 broken pages.** One real defect: the stylesheet 404'd on every page
because it lived outside `docs_dir`; fixed and re-verified at 200. Mermaid renders on the site (the
same library instance produced an 18 KB SVG). Responsive/phone layout was not checked.

## 9. GitHub Actions verification

Static review only; `actionlint` is not installed and no workflow has ever run. Reviewed: triggers,
least-privilege permissions (`contents: read`; Pages adds `pages: write` + `id-token: write`),
`needs:` ordering, validate-before-build, artifact path matching `site_dir`, no secrets in PR
context, deploy restricted to `main`. **Actual execution: not verified.**

## 10. Cross-platform testing

Full detail: [PHASE_7_CROSS_PLATFORM_AUDIT.md](PHASE_7_CROSS_PLATFORM_AUDIT.md).

Windows 3.14 and WSL2 Ubuntu 3.12: build check, validator, tests, docs build and capstone demo all
pass on both. Notebooks: 13/13 on Windows, **12/13 on Linux** — SE04's annotation defect — now 13/13
on both. macOS and Docker were not available; GitHub's runners were not exercised.

## 11. Regression testing

| Check | Command | Result |
|---|---|---|
| Notebooks match sources | `python tools/build_notebooks.py --check` | PASS — "All 13 notebooks match their sources." |
| Notebooks execute (fresh kernel) | `python tools/run_notebooks.py` | 13/13 PASS, both platforms |
| Test suite | `python -m pytest` | **103 passed, 1 warning in 5.21 s** (86 before; 17 added) |
| Repository validator | `python tools/validate_course.py` | **27 checks, 27 passed, result PASS** |
| Documentation | `python -m mkdocs build --strict` | PASS, 1.07 s, no warnings |
| Capstone demonstration | `python -m projects.capstone.demo` | 201/409/403/200/204/401/422 as recorded in `DEMO.md` |

The 17 new tests were written because four defects existed, not to raise a number: the capacity race
(verified by threads, not by a comment), transcript retention, withdrawn-enrolment grading, and the
schema constraints. No existing test was weakened or removed.

## 12. Defects identified

| # | Defect | Severity | Status |
|---|---|---|---|
| 1 | Concurrent enrolments could exceed capacity (3 successes, capacity 2) | High | Fixed + test |
| 2 | Shared SQLite connection raised `InterfaceError` under load | High | Fixed + test |
| 3 | SE04 failed on Python 3.12 (`NameError: Decimal_rate`) | High | Fixed, both platforms |
| 4 | Empty "Introduction" in SE02–SE11 | High | Fixed, rebuilt |
| 5 | Graded courses vanished from the transcript after a drop | Medium | Fixed + test |
| 6 | Course stylesheet 404 on every page | Medium | Fixed, verified |
| 7 | ADR-002 claimed a transaction the code did not use | Medium | Amended |
| 8 | Withdrawn enrolments could be graded (200) | Medium | Fixed + test |
| 9 | Foreign keys unenforced; subject not unique; no CHECKs | Medium | Fixed + test |
| 10 | SE05 taught the wrong fix for a capacity race | Medium | Fixed |
| 11 | README/ADR-001 described a structure the code lacks | Low | Fixed |
| 12 | Token error detail echoes the JWT exception | Low | Accepted, documented |
| 13 | Two PlantUML inaccuracies; use-case shown as flowchart | Low | Recorded |

## 13. Corrections made

Full detail with evidence and post-fix measurements:
[PHASE_7_REMEDIATION_LOG.md](PHASE_7_REMEDIATION_LOG.md).

Files changed: `projects/capstone/app.py` (capacity, locking, transcript, grade guard, schema);
`tests/test_capstone.py` (new, 17 tests); `tools/notebook_sources/SE02…SE11*.py` (introductions),
`SE04` (annotation), `SE05` (capacity sentence) and the 13 regenerated notebooks;
`docs/assets/css/extra.css` (moved from `site/assets/`); `mkdocs.yml` (nav);
`projects/capstone/README.md`, ADR-001, ADR-002, `site/README.md`; the seven Phase 7 reports.
No file was deleted except the dead `site/assets/` tree.

## 14. Outstanding limitations

- **GitHub Actions and Pages have never run.** The YAML reads correctly; that is all that is known.
- **No cohort has studied this material.** Study-hour estimates are planning figures.
- **Notebooks were executed headlessly**, never opened in JupyterLab; interactive behaviour (kernel
  restart from the UI, widgets) is untested.
- **"Expected output" blocks are not diffed automatically.** They were captured from real runs and
  spot-checked; a future edit could stale them.
- **macOS untested**; phone-width layout unchecked; no WCAG audit.
- **PlantUML is not published anywhere** — a site reader cannot see the formal UML.
- **Capstone simplifications** remain by design: in-memory SQLite, no migrations, no refresh or
  revocation, no outbox implementation (ADR-004 is explicitly "Proposed"), per-process signing
  secret unless configured.
- **Quiz keys and exam marks were not re-verified** in this audit beyond the implementation phase's
  reasoning review.

## 15. Publication recommendations

1. **Commit, then push a branch** and let `validate-course.yml` run; treat its first failure as
   information about the runner, not the course.
2. **Enable Pages**, deploy, and check three things on the live URL: stylesheet 200, a Mermaid
   diagram drawn, and a page's tables not overflowing.
3. **Render PlantUML in CI** (`apt-get install -y default-jre` + the jar, or the official Docker
   image) and commit the PNGs under `docs/assets/diagrams/`.
4. **Promote key notebook outputs to assertions** (the capacity numbers, the oversell count, the GPA
   values) so a stale "Expected output" fails a test instead of misleading a student.
5. **Add a Linux notebook job that fails the build**, matching what was just proved on WSL.
6. **Fix the two diagram inaccuracies** when the diagrams are next edited; both are one-line changes.
7. **Teach module 01 to a small cohort** and replace the 8-hour estimates with measurements.
