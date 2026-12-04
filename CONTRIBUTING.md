# Contributing

Thanks for improving the course. This repository is teaching material, so correctness and
honesty matter more than volume: a single wrong "expected output" teaches a wrong lesson
to every student who runs the notebook.

## 1. Set up

```bash
python -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
pip install -r requirements-dev.txt
python -m ipykernel install --user --name se-course
```

## 2. The one rule about notebooks

**Never edit `notebooks/*.ipynb` by hand.** Notebooks are generated artefacts:

- source of truth: `tools/notebook_sources/SE01…SE13.py` (percent format);
- generator: `python tools/build_notebooks.py`;
- drift check: `python tools/build_notebooks.py --check` (fails if a notebook is stale).

Percent format uses `# %% [markdown]` for prose and `# %%` for code. Prose lines are
written with a leading `# `, which the generator strips.

## 3. Before you open a pull request

```bash
python tools/build_notebooks.py          # regenerate
python tools/run_notebooks.py            # execute all 13 notebooks
python tools/validate_course.py          # structure / sections / secrets / links
pytest -q                                # example and repository tests
mkdocs build --strict                    # documentation builds with no warnings
```

All five must pass. If a check cannot run on your machine (for example Docker), say so in
the pull request and do not mark it as passing.

## 4. Content standards

1. **Every code cell runs from a fresh kernel**, and its documented output is the output
   you actually observed. If output varies (timing, UUIDs, thread scheduling), describe
   the shape and say so — never quote a value that will not reproduce.
2. **Explain why, not only how.** A design decision without its trade-off is incomplete.
3. **No secret, token, password or real personal data** anywhere, including notebooks and
   test fixtures. Use obviously synthetic data (`Hina Raza`, `s1`, `example.edu`).
4. **No paid service and no mandatory external infrastructure** in core material. If a
   module demonstrates Docker or PostgreSQL, it must also work without them or clearly
   mark the section optional.
5. **Cite real sources.** Do not invent references; prefer official documentation and
   well-known textbooks.
6. **Check technical claims** that students will memorise: HTTP semantics, CAP, the
   distinction between authentication and authorization, and the difference between
   scalability and performance are frequent sources of error.

## 5. Adding a lab, quiz or assignment

- Labs: `labs/labNN_topic.md`, sections: title, objectives, background, tools, tasks,
  expected results, testing instructions, deliverables, assessment criteria, extensions.
- Quizzes: `quizzes/quizNN_topic.md` with ≥ 10 MCQs and ≥ 5 scenario questions; the key
  goes in `quizzes/answers/quizNN_answers.md` and must list the reasoning, not just the
  letter.
- Assignments: `assignments/moduleNN_assignments.md` with at least two assignments, each
  labelled basic / intermediate / advanced, with a rubric.

## 6. Commit messages

Short imperative subject, then *why* the change was made. One logical change per commit.
Do not commit generated outputs of notebook execution, `.venv/`, or `site_build/`.

## 7. Reporting a problem

Open an issue with: the notebook or file, the section number, what you ran, what you
expected, and what happened. For a wrong expected output, include your Python version and
the exact output — that is usually enough to fix it in one pass.
