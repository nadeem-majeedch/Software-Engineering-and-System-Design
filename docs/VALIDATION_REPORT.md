# Validation Report

Every result below comes from a command run in this workspace on 3 December 2026, in the project
virtual environment (Python 3.12, Windows, Git Bash). Commands are given so they can be repeated.
Where a check could not be run, it is listed as **not run** rather than assumed to pass.

## 1. Summary

| # | Check | Command | Result |
|---|---|---|---|
| 1 | All notebooks execute from a fresh kernel | `python tools/run_notebooks.py` | **PASS** 13/13 |
| 2 | Notebooks match their generator sources | `python tools/build_notebooks.py --check` | **PASS** |
| 3 | Repository structure and hygiene | `python tools/validate_course.py` | **PASS** 27/27 checks |
| 4 | All automated tests | `python -m pytest -q` | **PASS** 86 passed |
| 5 | Site builds with warnings as errors | `python -m mkdocs build --strict` | **PASS** |
| 6 | Capstone demo end to end | `python -m projects.capstone.demo` | **PASS** (output in `projects/capstone/DEMO.md`) |
| 7 | PlantUML rendering | `java -jar plantuml.jar …` | **NOT RUN** — no Java runtime |
| 8 | GitHub Actions | push to GitHub | **NOT RUN** — repository not pushed |
| 9 | GitHub Pages deployment | `deploy-pages.yml` | **NOT RUN** — Pages never enabled |

## 2. Notebook execution

```text
$ python tools/run_notebooks.py
Executing 13 notebook(s) with kernel 'se-course' from ...\notebooks

[PASS] SE01_Software_Engineering_Foundations.ipynb             6.0s
[PASS] SE02_OOP_and_Design_Principles.ipynb                    2.4s
[PASS] SE03_SOLID_Principles.ipynb                             2.6s
[PASS] SE04_Design_Patterns.ipynb                              2.6s
[PASS] SE05_UML_and_Software_Modeling.ipynb                    1.6s
[PASS] SE06_Software_Testing.ipynb                             7.6s
[PASS] SE07_REST_API_Design.ipynb                              3.1s
[PASS] SE08_FastAPI_Development.ipynb                          4.0s
[PASS] SE09_Software_Architecture.ipynb                        2.4s
[PASS] SE10_Microservices.ipynb                                2.5s
[PASS] SE11_Distributed_Systems.ipynb                          2.4s
[PASS] SE12_System_Design_and_Scalability.ipynb                1.7s
[PASS] SE13_Capstone_Project.ipynb                             2.8s

13/13 notebooks executed successfully.
```

Each notebook is run in a fresh kernel with the course kernel selected, so a hidden dependency on
execution order would fail here. Total wall time is about 40 s on this machine.

**Known noise (benign):** the runner prints `[IPKernelApp] WARNING | Kernel is running over TCP
without encryption` and a `RuntimeWarning: Proactor event loop … zmq` on Windows. These come from
Jupyter's kernel transport, not from the course code.

## 3. Structural validation

`tools/validate_course.py` performs 27 checks: notebook count, nbformat validity, the 18 required
sections per notebook, absence of stored outputs, collection counts (13 labs, 5 integrated labs,
13 quizzes, 13 keys, 13 assignment files each holding two assignments, 5 syllabus files, 16
reference documents, 4 reports, 8 examples, ≥ 3 PlantUML and ≥ 3 Mermaid sources, capstone kit,
4 ADRs), MkDocs nav consistency (every nav page exists, no page missing from the nav), hygiene
(no secret-like strings, no placeholder text), and the presence of tests and CI workflows.

```text
$ python tools/validate_course.py
[PASS] 13 notebooks present — found 13
[PASS] notebooks are valid nbformat 4 JSON
[PASS] every notebook has the 18 required sections
[PASS] notebooks contain no stored outputs
... (27 checks) ...
checks: 27  passed: 27  failed: 0
result: PASS
```

Two notes on how the section check works, because it is the one that could hide a problem:

- It matches the **purpose** of a section, not one exact title. Module 12 titles its section 8
  "Worked System Design Problems" (which contains the computed results) and Module 13 titles its
  code section "Implementation". Both satisfy the requirement; the mapping table is in the script.
- It additionally requires at least 18 level-2 headings, so a notebook cannot satisfy the mapping
  by mentioning a keyword in prose.

The hygiene scan checks for AWS keys, private-key headers, Stripe-style keys, GitHub tokens and
database URLs with embedded passwords. `TODO` markers are deliberately **not** treated as
placeholders: they appear in student exercise scaffolds ("fill in the TODOs"), which is
intentional content.

## 4. Automated tests

```text
$ python -m pytest -q
........................................................................ [ 83%]
..............                                                           [100%]
86 passed in 4.24s  (a later run after the last edit: 86 passed in 9.96s)
```

Collected: 27 tests for the examples (`test_examples.py`), 14 for the HTTP examples
(`test_http_examples.py`) and 45 for the repository itself (`test_repository.py`).

Three test modules: `tests/test_examples.py` (domain behaviour of the eight examples),
`tests/test_http_examples.py` (REST and FastAPI examples through `TestClient`) and
`tests/test_repository.py` (structure, sections, generator drift, secrets, file counts).
All 86 pass, and the run above was made after the last edit to the repository.

What the tests actually cover:

| Example | Covered behaviour |
|---|---|
| `oop/library_system.py` | invariants, borrow/return rules, exact fine arithmetic |
| `solid/notifications.py` | strategy substitution without changing callers |
| `design_patterns/pipeline.py` | handler order, short-circuit, unknown event |
| `testing/fines.py` | cap behaviour, boundary day, money arithmetic |
| `rest_api/app.py` | 201 + `Location`, 409 duplicate, 304 `ETag`, 422 page size, 404 |
| `fastapi/student_api/main.py` | register, enrol, duplicate 409, 401 without token, 422 extra field |
| `microservices/run_demo.py` | idempotent replay, stock restored on decline, breaker opens |
| `system_design/capacity.py` | capacity model against the numbers printed in SE12 |

## 5. Site

```text
$ python -m mkdocs build --strict
INFO    -  Cleaning site directory
INFO    -  Building documentation to directory: ...\site_build
INFO    -  Documentation built in ... seconds
```

`--strict` turns warnings into errors, so this also proves that every internal link in the
documentation resolves and that every page is in the navigation.

## 6. Capstone

`python -m projects.capstone.demo` prints the sequence recorded in `projects/capstone/DEMO.md`,
including: `422` for a registration attempting `role: faculty` (mass assignment blocked), `201`
for enrolment, `409` for a duplicate, `403` when a student tries to grade, `200` when faculty
does, the transcript GPA `4.00`, the audit row with actor and old/new value, `204` on drop and
`201` on re-enrol (partial unique index), and `401` without a token.

## 7. What this report does not establish

- That the diagrams render (unverified).
- That the CI workflows succeed on GitHub (never executed).
- That the published site looks correct in a browser (built, not viewed through a browser here).
- That students can complete the material in the stated time (untested).
- That the notebook *text* expected outputs still match the printed values: they were captured from
  real runs and patched by hand where they differed, but no automated diff compares them.
