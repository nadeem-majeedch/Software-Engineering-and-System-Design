# Software Engineering and System Design

A complete, self-contained university course covering software engineering from
requirements through distributed system design, taught with Jupyter notebooks, labs,
projects and a documentation site.

**13 modules · 13 notebooks · 18 labs · 13 quiz sets · 26 assignments · 1 capstone**

---

## 1. Course overview

This course teaches how to design, build, test, document and scale maintainable
software. It starts with the software lifecycle and requirements, moves through
object-oriented design, SOLID, design patterns and UML, then into testing, REST APIs and
backend development with FastAPI, and finishes with architecture, microservices,
distributed systems and quantitative system design. The capstone integrates all of it in
one runnable system.

Two principles shape the material:

1. **Every executable example runs.** Each notebook executes top to bottom in a fresh
   kernel with the dependencies in `requirements.txt`, and each code cell is followed by
   the *actual* output it produces. The course's CI workflow executes all 13 notebooks on
   every change.
2. **Trade-offs are taught, not slogans.** No pattern, architecture or technology is
   presented as universally best. Microservices, sharding, caching and queues are each
   shown with their operational cost and failure modes, and several modules conclude that
   the simpler design is the correct one at the stated scale.

## 2. Target audience

- Undergraduate BS Computer Science students (years 2–4).
- Undergraduate BS Data Science students who need engineering depth.
- Learners with basic Python who want professional software-development practice.
- Self-taught developers filling gaps in design, testing and architecture.

**Assumed prior knowledge:** variables, functions, classes, lists/dicts, writing and
running a Python file, and using a terminal. No prior web, database, or cloud experience
is assumed.

## 3. Learning outcomes (CLOs)

| CLO | Outcome | Bloom | Assessed by |
|---|---|---|---|
| CLO1 | Explain software engineering concepts, SDLC models, requirements and quality attributes | Understand | M01 quiz, final exam |
| CLO2 | Apply OOP, SOLID and design patterns to build maintainable software | Apply | M02–M04 labs, assignments |
| CLO3 | Model systems with UML and architectural diagrams | Apply | M05 lab, capstone UML |
| CLO4 | Design and implement testing strategies and automated suites | Create | M06 lab, capstone tests |
| CLO5 | Design and implement secure, well-structured REST APIs | Create | M07–M08 labs, capstone API |
| CLO6 | Analyse architectures and evaluate monolithic vs microservice approaches | Analyse | M09–M10, final exam |
| CLO7 | Design scalable, reliable systems using distributed-systems principles | Analyse | M11–M12, design document |
| CLO8 | Develop, test, document and evaluate an integrated project | Create | M13 capstone |

Full mapping of CLOs to modules, activities and Bloom levels:
[`syllabus/learning-outcomes.md`](syllabus/learning-outcomes.md).

## 4. Module navigation

| # | Module | Notebook | Lab | Quiz |
|---|---|---|---|---|
| 01 | Introduction to Software Engineering | [`notebooks/SE01_Software_Engineering_Foundations.ipynb`](notebooks/SE01_Software_Engineering_Foundations.ipynb) | [`labs/lab01_sdlc_and_requirements.md`](labs/lab01_sdlc_and_requirements.md) | [`quizzes/quiz01_software_engineering.md`](quizzes/quiz01_software_engineering.md) |
| 02 | OOP and Software Design | [`SE02_OOP_and_Design_Principles.ipynb`](notebooks/SE02_OOP_and_Design_Principles.ipynb) | [`labs/lab02_oop_design.md`](labs/lab02_oop_design.md) | [`quizzes/quiz02_oop.md`](quizzes/quiz02_oop.md) |
| 03 | SOLID Principles and Clean Code | [`SE03_SOLID_Principles.ipynb`](notebooks/SE03_SOLID_Principles.ipynb) | [`labs/lab03_solid_refactoring.md`](labs/lab03_solid_refactoring.md) | [`quizzes/quiz03_solid.md`](quizzes/quiz03_solid.md) |
| 04 | Software Design Patterns | [`SE04_Design_Patterns.ipynb`](notebooks/SE04_Design_Patterns.ipynb) | [`labs/lab04_design_patterns.md`](labs/lab04_design_patterns.md) | [`quizzes/quiz04_design_patterns.md`](quizzes/quiz04_design_patterns.md) |
| 05 | UML and Software Modeling | [`SE05_UML_and_Software_Modeling.ipynb`](notebooks/SE05_UML_and_Software_Modeling.ipynb) | [`labs/lab05_uml_modeling.md`](labs/lab05_uml_modeling.md) | [`quizzes/quiz05_uml.md`](quizzes/quiz05_uml.md) |
| 06 | Software Testing and QA | [`SE06_Software_Testing.ipynb`](notebooks/SE06_Software_Testing.ipynb) | [`labs/lab06_testing.md`](labs/lab06_testing.md) | [`quizzes/quiz06_testing.md`](quizzes/quiz06_testing.md) |
| 07 | REST API Design | [`SE07_REST_API_Design.ipynb`](notebooks/SE07_REST_API_Design.ipynb) | [`labs/lab07_rest_api.md`](labs/lab07_rest_api.md) | [`quizzes/quiz07_rest_api.md`](quizzes/quiz07_rest_api.md) |
| 08 | Backend with FastAPI | [`SE08_FastAPI_Development.ipynb`](notebooks/SE08_FastAPI_Development.ipynb) | [`labs/lab08_fastapi_backend.md`](labs/lab08_fastapi_backend.md) | [`quizzes/quiz08_fastapi.md`](quizzes/quiz08_fastapi.md) |
| 09 | Software Architecture | [`SE09_Software_Architecture.ipynb`](notebooks/SE09_Software_Architecture.ipynb) | [`labs/lab09_architecture.md`](labs/lab09_architecture.md) | [`quizzes/quiz09_architecture.md`](quizzes/quiz09_architecture.md) |
| 10 | Microservices Architecture | [`SE10_Microservices.ipynb`](notebooks/SE10_Microservices.ipynb) | [`labs/lab10_microservices.md`](labs/lab10_microservices.md) | [`quizzes/quiz10_microservices.md`](quizzes/quiz10_microservices.md) |
| 11 | Distributed Systems | [`SE11_Distributed_Systems.ipynb`](notebooks/SE11_Distributed_Systems.ipynb) | [`labs/lab11_distributed_systems.md`](labs/lab11_distributed_systems.md) | [`quizzes/quiz11_distributed_systems.md`](quizzes/quiz11_distributed_systems.md) |
| 12 | System Design and Scalability | [`SE12_System_Design_and_Scalability.ipynb`](notebooks/SE12_System_Design_and_Scalability.ipynb) | [`labs/lab12_system_design.md`](labs/lab12_system_design.md) | [`quizzes/quiz12_system_design.md`](quizzes/quiz12_system_design.md) |
| 13 | Integrated Capstone | [`SE13_Capstone_Project.ipynb`](notebooks/SE13_Capstone_Project.ipynb) | [`labs/lab13_capstone.md`](labs/lab13_capstone.md) | [`quizzes/quiz13_capstone.md`](quizzes/quiz13_capstone.md) |

Integrated labs combining several modules are in
[`labs/integrated/`](labs/integrated/) (OOP+SOLID+patterns, UML+architecture,
FastAPI+database+testing, microservices, system design+performance).

## 5. Repository structure

```text
Software-Engineering-and-System-Design/
├── README.md                      you are here
├── LICENSE  CONTRIBUTING.md  CODE_OF_CONDUCT.md
├── requirements.txt               runtime dependencies
├── requirements-dev.txt           test, build and documentation dependencies
├── syllabus/                      5 documents: outline, schedule, CLOs, assessment, map
├── notebooks/                     13 module notebooks (generated, no outputs committed)
├── labs/                         13 module labs + integrated/ (5 cross-module labs)
├── assignments/                  26 assignments (2 per module) with rubrics
├── quizzes/                      13 quiz sets + answers/ (instructor-only keys)
├── assessments/                  final exam, grading rubrics, assessment matrix
├── projects/                     project briefs + capstone kit
├── examples/                     standalone runnable code by topic (8 packages)
├── diagrams/                     4 PlantUML + 3 Mermaid sources, with an index
├── docs/                         16 reference documents, glossary, roadmap, audit reports
├── tests/                        pytest suite for examples and repository checks
├── site/                         MkDocs theme assets (the pages live in docs/)
├── mkdocs.yml                    site configuration
└── .github/workflows/            validate-course.yml, deploy-pages.yml
```

## 6. Installation

Requires **Python 3.10+** (developed and validated on 3.12). A virtual environment is
strongly recommended.

```bash
git clone <your-fork-url> Software-Engineering-and-System-Design
cd Software-Engineering-and-System-Design

python -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate

pip install -r requirements.txt
```

For development (tests, notebook rebuild, documentation site):

```bash
pip install -r requirements-dev.txt
python -m ipykernel install --user --name se-course --display-name "Python (SE course)"
```

No Docker, PostgreSQL, cloud account or paid service is required for any core module.
Modules 10 and 13 *describe* container and PostgreSQL deployment and provide optional
files; the notebooks and tests run without them.

## 7. Running the notebooks

```bash
jupyter lab notebooks/
```

Open any `SE01…SE13` notebook and run it top to bottom (**Kernel → Restart & Run All**).
Each notebook is self-contained: it imports what it needs, creates its own data, and does
not depend on another notebook having been run.

Notebooks are committed **without outputs** so diffs stay reviewable. The outputs you
see documented in each notebook are the real outputs, captured when the notebook was
validated.

### Rebuilding notebooks

Notebooks are authored as percent-format Python for reviewable diffs and generated from
`tools/notebook_sources/*.py`:

```bash
python tools/build_notebooks.py            # regenerate notebooks/*.ipynb
python tools/build_notebooks.py --check    # fail if a notebook is stale
```

### Executing every notebook (course gate)

```bash
python tools/run_notebooks.py              # all 13, uses kernel "se-course"
python tools/run_notebooks.py SE06 SE12    # a subset
```

## 8. Running the practical projects

| Project | Command |
|---|---|
| OOP / SOLID / patterns examples | `python -m examples.oop.library_system` |
| REST API | `uvicorn examples.rest_api.app:app --reload` → `/docs` |
| FastAPI student API | `uvicorn examples.fastapi.student_api.main:app --reload` |
| Microservices demo | `python examples/microservices/run_demo.py` (in-process gateway, no Docker) |
| Capstone | `uvicorn projects.capstone.app:app --reload` |
| Test suite | `pytest -q` |

Every HTTP example exposes interactive OpenAPI documentation at `/docs`, which is also
how the labs ask you to explore it.

## 9. Assessment structure

| Component | Weight | Where |
|---|---|---|
| Module quizzes (13) | 10 % | `quizzes/` |
| Module labs (13) | 20 % | `labs/` |
| Assignments (best 10 of 13) | 20 % | `assignments/` |
| Integrated labs (5) | 10 % | `labs/integrated/` |
| Final examination | 20 % | `assessments/final_exam.md` |
| Capstone project | 20 % | `projects/capstone/`, rubric in `assessments/` |

Answer keys and marking guides are in `quizzes/answers/` and `assessments/rubrics/` and
are intended for instructors. Full plan: [`syllabus/assessment-plan.md`](syllabus/assessment-plan.md).

## 10. Validation

```bash
pytest -q                     # unit tests for examples and repository checks
python tools/validate_course.py   # structure, notebook, section, secret and link checks
python tools/build_notebooks.py --check
mkdocs build --strict         # documentation site
```

Current results, including what was **not** verified, are recorded in
[`docs/VALIDATION_REPORT.md`](docs/VALIDATION_REPORT.md) and
[`docs/KNOWN_LIMITATIONS.md`](docs/KNOWN_LIMITATIONS.md).

## 11. Documentation site

```bash
pip install -r requirements-dev.txt
mkdocs serve          # http://127.0.0.1:8000
mkdocs build          # output in site_build/
```

Deployment to GitHub Pages is configured in `.github/workflows/deploy-pages.yml` and is
**manual-only** (`workflow_dispatch`) so that nothing is published without the owner
enabling it.

## 12. Contributing

See [`CONTRIBUTING.md`](CONTRIBUTING.md). In short: edit `tools/notebook_sources/*.py`,
never the generated `.ipynb`; run `tools/build_notebooks.py` and
`tools/run_notebooks.py` before opening a pull request; keep every documented output
truthful.

## 13. Licence and attribution

Released under the MIT Licence — see [`LICENSE`](LICENSE).

**Before publishing, the owner must confirm two things** (this repository deliberately
does not assume them):

1. **Ownership.** If any part of the material was produced under an institutional
   contract or is derived from a university's own course notes, the institution may hold
   rights that the author cannot license under MIT. Confirm this before publishing.
2. **Third-party material.** All prose, code and diagrams here are original. Textbook
   references in "Further reading" are citations, not reproduced content. No copyrighted
   figures, chapters or proprietary course material are included. If you add any,
   record the source and licence in `docs/ATTRIBUTION.md`.

## 14. Acknowledgements

The course structure follows established software-engineering curricula; the technical
content is grounded in the references cited in each module (Kleppmann, Fowler, Martin,
Evans, Nygard, Sommerville, Pressman, and the official Python/FastAPI/PostgreSQL
documentation). Errors and omissions are the author's.
