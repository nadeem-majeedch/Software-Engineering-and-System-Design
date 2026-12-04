# Final Implementation Report

**Repository:** `Software-Engineering-and-System-Design`
**Date:** 3 December 2026
**Verdict:** **PASS WITH WARNINGS** — every required artefact exists and every executable check
that could be run in this environment passes; four optional checks were not run (see
[Known limitations](KNOWN_LIMITATIONS.md) and [Validation report](VALIDATION_REPORT.md)).

## 1. What was built

A complete 13-module course: teaching notebooks that run, labs, assignments, quizzes with
instructor keys, assessments, runnable reference code, diagrams as source, a documentation site
and CI.

| Area | Delivered | Verified how |
|---|---|---|
| Modules | 13 notebooks (SE01–SE13), 18 fixed sections each | all executed from a fresh kernel; 13/13 PASS |
| Labs | 13 module labs + 5 integrated labs | reviewed against notebook content; not auto-graded |
| Assignments | 13 files holding 26 assignments (2 per module) | structural check |
| Quizzes | 13 quizzes + 13 separate answer keys | structural check; keys reviewed for reasoning |
| Assessments | final exam (100 marks), marking guide, capstone rubric, assessment matrix | self-consistent mark totals checked by hand |
| Examples | 8 runnable programs across 8 topic folders | imported and exercised by `pytest` |
| Capstone kit | brief, reference app, demo script, 4 ADRs | demo script run; output recorded in `DEMO.md` |
| Diagrams | 4 PlantUML + 3 Mermaid sources + index | sources reviewed; **not rendered** (no Java/PlantUML installed) |
| Documentation | 16 reference docs + glossary/terminology/roadmap/troubleshooting + 2 course pages | site built with `--strict` |
| Site | `mkdocs.yml`, Material theme, custom CSS | `mkdocs build --strict` |
| CI | `validate-course.yml`, `deploy-pages.yml` | YAML reviewed; **never executed on GitHub** |
| Tooling | `build_notebooks.py` (with `--check`), `run_notebooks.py`, `dev_check_nb.py`, `validate_course.py` | all run locally |

## 2. Design decisions that shape the material

1. **Notebooks are generated from percent-format sources.** `tools/notebook_sources/*.py` is the
   reviewable text; `tools/build_notebooks.py` produces the `.ipynb` files, and `--check` fails if
   they drift. Reviewing a notebook as JSON is impractical, and drift between a notebook and its
   source is the single most common defect in course repositories.
2. **Notebooks are committed without outputs.** They are executed in CI and locally
   (`run_notebooks.py`), so a stale printed output cannot masquerade as a result. Expected outputs
   are written as text inside the notebook, taken from real runs.
3. **Standard library first.** Money uses `Decimal`, hashing uses `hashlib.scrypt`, tokens use
   PyJWT, persistence uses SQLite in memory. Only Modules 07–08 require a web framework, because
   there the framework is the subject. No Docker, no cloud account, no paid service.
4. **Honest failure demos.** Several notebooks demonstrate a defect and then the fix: the
   oversold stock counter (SE11), the drop-then-re-enrol unique-constraint bug (SE13), naive vs
   versioned caches (SE11), mass assignment returning 422 (SE08, SE13). Teaching material that
   only shows working code leaves students unable to diagnose the failures they will actually meet.
5. **Two assignments per module in one file.** The requirement is two assignments per module; one
   file with two clearly separated briefs is easier to navigate than 26 near-empty files, and the
   rubric in `assessments/assessment_matrix.md` maps them individually.
6. **The site is built from `docs/` only.** Labs, assignments and quizzes are repository
   artefacts; publishing quiz answers on a public site would defeat their purpose.

## 3. What each module contains

Every notebook has the same 18 sections, in this order: introduction, objectives, prerequisites,
core concepts, real-world examples, diagrams, Python implementation, expected output, exercises,
common errors, best practices, summary, MCQs, short-answer questions, scenario questions,
programming exercises, assignment, further reading. The learner never has to hunt for the
exercises, and the instructor can point to a section number.

## 4. Coverage of the requested curriculum

See [COURSE_COVERAGE_MATRIX.md](COURSE_COVERAGE_MATRIX.md) for the module-by-module table. Every
requested subject is covered by a module, a lab, a quiz, two assignments and a reference page:
lifecycles and requirements, OOP, SOLID, design patterns, UML, testing, REST, FastAPI,
architecture, microservices, distributed systems, system design and a capstone.

## 5. Verification actually performed

| Check | Command | Result |
|---|---|---|
| Notebooks execute from a fresh kernel | `python tools/run_notebooks.py` | **13/13 PASS**, 1.6 s–7.6 s each |
| Notebooks match their sources | `python tools/build_notebooks.py --check` | PASS |
| Repository structure, notebook sections, hygiene | `python tools/validate_course.py` | **PASS** 27/27 checks |
| Example, HTTP and repository tests | `python -m pytest -q` | **PASS** 86 tests |
| Site builds with warnings as errors | `python -m mkdocs build --strict` | **PASS** (1.4 s) |

## 6. What was not verified

Stated here rather than buried, because a report that claims everything was checked is not
credible:

- **PlantUML rendering.** The `.puml` sources were written and syntax-reviewed but not rendered:
  no Java/PlantUML runtime is installed in this environment. A syntax error in a diagram is
  therefore possible.
- **GitHub Actions.** Both workflows are written and reviewed but never ran: the repository was
  not pushed.
- **GitHub Pages.** Never enabled; the deploy workflow has never executed.
- **JupyterLab/Notebook UI.** Notebooks were executed headlessly with `nbclient`; the interactive
  experience (widgets, scrolling, kernel restart from the UI) was not exercised.
- **Pedagogical validation.** Nobody has taught this material. Timing estimates (8 study hours
  per module) are planning figures, not measurements of student effort.
- **Windows-specific paths in CI.** CI targets Ubuntu; the notebooks were executed on Windows,
  and file-path code is written to be platform-neutral, but the suite has not run on Linux.

## 7. Repository shape

```text
notebooks/      13 SE*.ipynb
labs/           13 module labs, integrated/ 5 cross-module labs
assignments/    13 files, 26 assignments
quizzes/        13 quizzes, answers/ 13 keys
assessments/    final exam, marking guide, capstone rubric, assessment matrix
docs/           16 reference pages + 2 course pages + 4 reports
examples/       8 topic folders with entry points
projects/       capstone kit + alternative briefs
diagrams/       plantuml/ 4, mermaid/ 3
syllabus/       5 documents
tools/          build/run/validate/dev-check scripts
tests/          3 pytest modules
site/           theme assets
.github/        validate-course.yml, deploy-pages.yml
```

## 8. Recommended next steps (not done)

1. Render the diagrams in CI and fail the build on a parse error.
2. Push to GitHub, watch `validate-course.yml`, then enable Pages.
3. Teach Module 01 to a real cohort and record actual completion times; adjust the 8-hour estimate.
4. Add a Linux CI run of `run_notebooks.py` to catch platform-specific code (already in the
   workflow, but unproven).
