"""Repository structure checks: the course's own acceptance criteria, as tests.

These run fast and catch the failure modes that matter for teaching material:
a missing notebook, a notebook whose sources drifted from the generator, a missing
required section, a committed output, or a secret in the tree.
"""

from __future__ import annotations

import json
import re
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
NOTEBOOKS = sorted((ROOT / "notebooks").glob("SE*.ipynb"))
SOURCES = sorted((ROOT / "tools" / "notebook_sources").glob("SE*.py"))

# Each entry is (canonical section, accepted heading fragments). The notebooks use their own
# section titles for a few modules -- Module 12 title section 8 "Worked System Design Problems"
# (which contains the measured outputs) and Module 13 titles its code section "Implementation" --
# so the check is on the section's *purpose*, not on one exact string.
REQUIRED_SECTIONS = [
    ("introduction", ("Introduction", "Overview")),
    ("objectives", ("Learning Objectives",)),
    ("prerequisites", ("Prerequisites",)),
    ("core concepts", ("Conceptual Explanations", "Problem Statement", "Requirements")),
    ("real-world examples", ("Real-World", "Real World", "Context")),
    ("diagrams", ("Diagram", "UML Document", "Visualisation", "Visualization")),
    ("python implementation", ("Python Code", "Python Implementation", "Implementation")),
    ("expected output", ("Expected Output", "Worked")),
    ("exercises", ("Exercise", "Practical", "Milestone")),
    ("common errors", ("Common Errors", "Troubleshooting")),
    ("best practices", ("Best Practices",)),
    ("summary", ("Summary",)),
    ("multiple-choice questions", ("Multiple-Choice",)),
    ("short-answer questions", ("Short-Answer",)),
    ("scenario questions", ("Scenario",)),
    ("programming exercises", ("Programming Exercises",)),
    ("assignment", ("Assignment",)),
    ("further reading", ("Further Reading",)),
]


def test_thirteen_notebooks_and_sources():
    assert len(NOTEBOOKS) == 13, [p.name for p in NOTEBOOKS]
    assert len(SOURCES) == 13, [p.name for p in SOURCES]
    assert [p.stem.split("_")[0] for p in NOTEBOOKS] == [f"SE{i:02d}" for i in range(1, 14)]


@pytest.mark.parametrize("notebook", NOTEBOOKS, ids=lambda p: p.name)
def test_notebook_is_valid_nbformat_v4(notebook: Path):
    data = json.loads(notebook.read_text(encoding="utf-8"))
    assert data["nbformat"] == 4
    assert data["metadata"]["kernelspec"]["language"] == "python"
    assert data["cells"], "notebook has no cells"
    for cell in data["cells"]:
        assert cell["cell_type"] in {"markdown", "code"}
        assert isinstance(cell["source"], list)


@pytest.mark.parametrize("notebook", NOTEBOOKS, ids=lambda p: p.name)
def test_notebook_has_no_committed_outputs(notebook: Path):
    data = json.loads(notebook.read_text(encoding="utf-8"))
    for cell in data["cells"]:
        if cell["cell_type"] == "code":
            assert cell.get("outputs", []) == [], f"{notebook.name} contains outputs"
            assert cell.get("execution_count") is None


@pytest.mark.parametrize("notebook", NOTEBOOKS, ids=lambda p: p.name)
def test_notebook_contains_required_sections(notebook: Path):
    text = "\n".join(
        "".join(cell["source"]) for cell in
        json.loads(notebook.read_text(encoding="utf-8"))["cells"]
        if cell["cell_type"] == "markdown"
    )
    headings = [line for line in text.splitlines() if line.startswith('## ')]
    missing = [
        label for label, alternatives in REQUIRED_SECTIONS
        if not any(alt in heading for heading in headings for alt in alternatives)
    ]
    assert not missing, f'{notebook.name} missing: {missing}'
    assert len(headings) >= 18, f"{notebook.name} has only {len(headings)} level-2 headings"


def test_notebooks_are_generated_from_sources():
    """`build_notebooks.py --check` must pass; running it here keeps CI honest."""
    import subprocess
    import sys

    result = subprocess.run([sys.executable, str(ROOT / "tools" / "build_notebooks.py"),
                             "--check"], capture_output=True, text=True, cwd=ROOT)
    assert result.returncode == 0, result.stdout + result.stderr


def test_no_secrets_in_tracked_files():
    patterns = [
        re.compile(r"AKIA[0-9A-Z]{16}"),
        re.compile(r"-----BEGIN (RSA |EC |OPENSSH )?PRIVATE KEY-----"),
        re.compile(r"sk-[A-Za-z0-9]{20,}"),
        re.compile("postgres" + "://" + r"[^\s:]+:[^\s@]+@"),
    ]
    offenders = []
    for path in ROOT.rglob("*"):
        if not path.is_file() or ".venv" in path.parts or "site_build" in path.parts:
            continue
        if path.suffix not in {".py", ".md", ".yml", ".yaml", ".ipynb", ".txt", ".json"}:
            continue
        text = path.read_text(encoding="utf-8", errors="ignore")
        for pattern in patterns:
            if pattern.search(text):
                offenders.append(str(path.relative_to(ROOT)))
    assert not offenders, offenders


def test_required_top_level_files_exist():
    required = [
        "README.md", "LICENSE", "CONTRIBUTING.md", "CODE_OF_CONDUCT.md",
        "requirements.txt", "requirements-dev.txt", ".gitignore", "mkdocs.yml",
        "syllabus/course-outline.md", "syllabus/course-schedule.md",
        "syllabus/learning-outcomes.md", "syllabus/assessment-plan.md",
        "syllabus/curriculum-map.md",
        "assessments/final_exam.md", "assessments/capstone_rubric.md",
        "assessments/assessment_matrix.md",
        "docs/glossary.md", "docs/learning-roadmap.md", "docs/troubleshooting-guide.md",
        "docs/FINAL_IMPLEMENTATION_REPORT.md", "docs/COURSE_COVERAGE_MATRIX.md",
        "docs/VALIDATION_REPORT.md", "docs/KNOWN_LIMITATIONS.md",
        ".github/workflows/validate-course.yml", ".github/workflows/deploy-pages.yml",
        "tools/validate_course.py",
    ]
    missing = [p for p in required if not (ROOT / p).exists()]
    assert not missing, missing


def test_labs_and_quizzes_cover_every_module():
    labs = sorted((ROOT / "labs").glob("lab*.md"))
    integrated = sorted((ROOT / "labs" / "integrated").glob("*.md"))
    quizzes = sorted((ROOT / "quizzes").glob("quiz*.md"))
    answers = sorted((ROOT / "quizzes" / "answers").glob("*.md"))
    assert len(labs) == 13, [p.name for p in labs]
    assert len(integrated) >= 5, [p.name for p in integrated]
    assert len(quizzes) == 13, [p.name for p in quizzes]
    assert len(answers) == 13, [p.name for p in answers]


def test_no_empty_markdown_files():
    empty = [str(p.relative_to(ROOT)) for p in ROOT.rglob("*.md")
             if p.stat().st_size < 200
             and not {".venv", "site_build"} & set(p.parts)]
    assert not empty, empty
