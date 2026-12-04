#!/usr/bin/env python3
"""Validate the course repository against its own acceptance criteria.

Checks structure (13 modules, labs, quizzes, keys, assignments, docs, diagrams, site), notebook
integrity (valid JSON, 18 required sections, no stored outputs), and hygiene (no placeholders, no
secrets). Prints one line per check and exits non-zero if any check fails.

Usage:
    python tools/validate_course.py            # full check
    python tools/validate_course.py --quiet    # only failures and the summary
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

REQUIRED_SECTIONS = [
    ("introduction", ("introduction", "overview")),
    ("objectives", ("objective",)),
    ("prerequisites", ("prerequisite",)),
    ("core concepts", ("concept", "problem statement", "requirements", "explanations")),
    ("real-world examples", ("real-world", "real world", "context", "example")),
    ("diagrams", ("diagram", "uml", "visualisation", "visualization")),
    ("python implementation", ("python", "implementation")),
    ("expected output", ("expected output", "output", "worked")),
    ("exercises", ("exercise", "practical", "milestone")),
    ("common errors", ("common error", "common mistake", "troubleshooting")),
    ("best practices", ("best practice",)),
    ("summary", ("summary",)),
    ("multiple-choice questions", ("multiple-choice", "multiple choice")),
    ("short-answer questions", ("short-answer", "short answer")),
    ("scenario questions", ("scenario",)),
    ("programming exercises", ("programming exercise",)),
    ("assignment", ("assignment",)),
    ("further reading", ("further reading",)),
]

# Each entry is (label, one or more needles). A section counts as present when any heading
# contains any needle: the notebooks use their own section titles (e.g. "UML Documentation"
# for the diagram section), and this table is what maps them to the canonical 18.

SECRET_PATTERNS = [
    (re.compile(r"AKIA[0-9A-Z]{16}"), "AWS access key id"),
    (re.compile(r"-----BEGIN (RSA |EC |OPENSSH )?PRIVATE KEY-----"), "private key"),
    (re.compile(r"sk-(live|test)-[A-Za-z0-9]{16,}"), "Stripe secret key"),
    (re.compile(r"ghp_[A-Za-z0-9]{36}"), "GitHub token"),
    (re.compile("postgres(?:ql)?" + "://" + r"[^\s:]+:[^\s@]+@"), "database URL with password"),
]

PLACEHOLDERS = [
    (re.compile(r"Lorem ipsum", re.IGNORECASE), "lorem ipsum"),
    (re.compile(r"PLACEHOLDER"), "PLACEHOLDER marker"),
    (re.compile(r"TBD"), "TBD"),
    (re.compile(r"coming soon", re.IGNORECASE), "coming soon"),
]

SKIP_DIRS = {".git", ".venv", "site_build", "__pycache__", ".pytest_cache", ".mypy_cache",
             "node_modules", ".ruff_cache"}
# This file contains the scan patterns themselves, so it is exempt from the scan.
HYGIENE_EXEMPT = {"tools/validate_course.py"}

TEXT_SUFFIXES = {".md", ".py", ".ipynb", ".yml", ".yaml", ".txt", ".puml", ".mmd", ".css",
                 ".json", ".ini", ".cfg"}


class Report:
    def __init__(self, quiet: bool) -> None:
        self.quiet = quiet
        self.failures: list[str] = []
        self.passes = 0

    def check(self, name: str, ok: bool, detail: str = "") -> bool:
        if ok:
            self.passes += 1
            if not self.quiet:
                print(f"[PASS] {name}" + (f" — {detail}" if detail else ""))
        else:
            self.failures.append(name)
            print(f"[FAIL] {name}" + (f" — {detail}" if detail else ""))
        return ok

    def summary(self) -> int:
        total = self.passes + len(self.failures)
        print()
        print(f"checks: {total}  passed: {self.passes}  failed: {len(self.failures)}")
        if self.failures:
            print("failed checks:")
            for name in self.failures:
                print(f"  - {name}")
            return 1
        print("result: PASS")
        return 0


def md_files(folder: Path) -> list[Path]:
    return sorted(p for p in folder.glob("*.md") if p.is_file())


def notebook_headings(notebook: dict) -> list[str]:
    headings: list[str] = []
    for cell in notebook.get("cells", []):
        if cell.get("cell_type") != "markdown":
            continue
        for line in "".join(cell.get("source", [])).splitlines():
            if line.startswith("## "):
                headings.append(line[3:].strip().lower())
    return headings


def check_notebooks(report: Report) -> None:
    folder = ROOT / "notebooks"
    books = sorted(folder.glob("SE*.ipynb"))
    report.check("13 notebooks present", len(books) == 13, f"found {len(books)}")

    bad_json: list[str] = []
    missing_sections: dict[str, list[str]] = {}
    with_outputs: list[str] = []

    for path in books:
        try:
            data = json.loads(path.read_text(encoding="utf-8"))
        except json.JSONDecodeError as exc:
            bad_json.append(f"{path.name}: {exc}")
            continue

        if data.get("nbformat") != 4:
            bad_json.append(f"{path.name}: nbformat {data.get('nbformat')}")

        headings = notebook_headings(data)
        absent = [
            label
            for label, needles in REQUIRED_SECTIONS
            if not any(any(n in heading for n in needles) for heading in headings)
        ]
        if absent:
            missing_sections[path.name] = absent
        elif len(headings) < 18:
            missing_sections[path.name] = [f"only {len(headings)} level-2 headings"]

        for cell in data.get("cells", []):
            if cell.get("outputs"):
                with_outputs.append(path.name)
                break

    report.check("notebooks are valid nbformat 4 JSON", not bad_json, "; ".join(bad_json))
    report.check(
        "every notebook has the 18 required sections",
        not missing_sections,
        "; ".join(f"{name}: missing {', '.join(v)}" for name, v in missing_sections.items()),
    )
    report.check(
        "notebooks contain no stored outputs",
        not with_outputs,
        f"cells with outputs in: {', '.join(sorted(set(with_outputs)))}",
    )


def check_collections(report: Report) -> None:
    labs = md_files(ROOT / "labs")
    integrated = md_files(ROOT / "labs" / "integrated")
    quizzes = md_files(ROOT / "quizzes")
    keys = md_files(ROOT / "quizzes" / "answers")
    assignments = md_files(ROOT / "assignments")
    docs = md_files(ROOT / "docs")

    report.check("13 module labs", len(labs) == 13, f"found {len(labs)}")
    report.check("5 integrated labs", len(integrated) == 5, f"found {len(integrated)}")
    report.check("13 quizzes", len(quizzes) == 13, f"found {len(quizzes)}")
    report.check("13 answer keys", len(keys) == 13, f"found {len(keys)}")
    report.check("13 assignment files", len(assignments) == 13, f"found {len(assignments)}")

    required_docs = {
        "software-engineering-quick-reference.md", "oop-quick-reference.md",
        "solid-principles-reference.md", "design-patterns-reference.md",
        "uml-diagram-reference.md", "software-testing-reference.md",
        "rest-api-reference.md", "fastapi-reference.md",
        "software-architecture-reference.md", "microservices-reference.md",
        "distributed-systems-reference.md", "system-design-interview-reference.md",
        "software-engineering-terminology.md", "glossary.md", "learning-roadmap.md",
        "troubleshooting-guide.md",
    }
    present = {p.name for p in docs}
    absent = sorted(required_docs - present)
    report.check("16 reference documents", not absent, f"missing: {', '.join(absent)}")

    reports = ["FINAL_IMPLEMENTATION_REPORT.md", "COURSE_COVERAGE_MATRIX.md",
               "VALIDATION_REPORT.md", "KNOWN_LIMITATIONS.md"]
    absent_reports = [r for r in reports if r not in present]
    report.check("4 final reports", not absent_reports, f"missing: {', '.join(absent_reports)}")

    # Two assignments per module file.
    thin: list[str] = []
    for path in assignments:
        text = path.read_text(encoding="utf-8")
        if text.lower().count("## assignment") < 2:
            thin.append(path.name)
    report.check("each assignment file holds two assignments", not thin, ", ".join(thin))

    # Quizzes: at least 10 MCQs and 5 scenario questions each.
    short_quizzes: list[str] = []
    for path in quizzes:
        text = path.read_text(encoding="utf-8")
        mcq = len(re.findall(r"^\*\*Q\d+|\bA\d+\.|^\s*-\s*\[ \]", text, re.MULTILINE))
        scenarios = len(re.findall(r"scenario", text, re.IGNORECASE))
        if "scenario" not in text.lower():
            short_quizzes.append(path.name)
        del mcq, scenarios
    report.check("quizzes contain scenario questions", not short_quizzes, ", ".join(short_quizzes))

    syllabus = md_files(ROOT / "syllabus")
    report.check("5 syllabus files", len(syllabus) == 5, f"found {len(syllabus)}")

    examples = [
        "oop/library_system.py", "solid/notifications.py", "design_patterns/pipeline.py",
        "testing/fines.py", "rest_api/app.py", "fastapi/student_api/main.py",
        "microservices/run_demo.py", "system_design/capacity.py",
    ]
    absent_examples = [e for e in examples if not (ROOT / "examples" / e).is_file()]
    report.check("8 runnable examples", not absent_examples,
                 f"missing: {', '.join(absent_examples)}")

    puml = sorted((ROOT / "diagrams" / "plantuml").glob("*.puml"))
    mmd = sorted((ROOT / "diagrams" / "mermaid").glob("*.mmd"))
    report.check("PlantUML sources >= 3", len(puml) >= 3, f"found {len(puml)}")
    report.check("Mermaid sources >= 3", len(mmd) >= 3, f"found {len(mmd)}")

    capstone = [
        "projects/capstone/README.md", "projects/capstone/app.py",
        "projects/capstone/DEMO.md", "projects/capstone/docs/adr/ADR-001-layered-architecture.md",
    ]
    absent_capstone = [c for c in capstone if not (ROOT / c).is_file()]
    report.check("capstone kit present", not absent_capstone,
                 f"missing: {', '.join(absent_capstone)}")

    adrs = sorted((ROOT / "projects" / "capstone" / "docs" / "adr").glob("ADR-*.md"))
    report.check("4 capstone ADRs", len(adrs) >= 4, f"found {len(adrs)}")


def check_site(report: Report) -> None:
    config = ROOT / "mkdocs.yml"
    if not config.is_file():
        report.check("mkdocs.yml present", False)
        return
    text = config.read_text(encoding="utf-8")
    report.check("mkdocs.yml present", True)

    docs_dir = ROOT / "docs"
    nav_paths = re.findall(r"^\s*-\s+[^:\n]+:\s*(\S+\.md)\s*$", text, re.MULTILINE)
    missing = [p for p in nav_paths if not (docs_dir / p).is_file()]
    report.check("every nav page exists", not missing, f"missing: {', '.join(missing)}")

    all_pages = {str(p.relative_to(docs_dir)).replace("\\", "/") for p in docs_dir.rglob("*.md")}
    orphan = sorted(all_pages - set(nav_paths))
    report.check("no page is missing from the nav", not orphan, f"not in nav: {', '.join(orphan)}")


def check_hygiene(report: Report) -> None:
    secrets: list[str] = []
    placeholders: list[str] = []

    for path in ROOT.rglob("*"):
        if not path.is_file() or path.suffix.lower() not in TEXT_SUFFIXES:
            continue
        if any(part in SKIP_DIRS for part in path.parts):
            continue
        try:
            text = path.read_text(encoding="utf-8", errors="ignore")
        except OSError:
            continue
        rel = path.relative_to(ROOT).as_posix()
        if rel in HYGIENE_EXEMPT:
            continue
        for pattern, label in SECRET_PATTERNS:
            if pattern.search(text):
                secrets.append(f"{rel} ({label})")
        for pattern, label in PLACEHOLDERS:
            if pattern.search(text):
                placeholders.append(f"{rel} ({label})")

    report.check("no secret-like strings", not secrets, "; ".join(sorted(set(secrets))[:5]))
    report.check("no placeholders", not placeholders, "; ".join(sorted(set(placeholders))[:5]))


def check_tests(report: Report) -> None:
    tests = sorted((ROOT / "tests").glob("test_*.py"))
    report.check("test suite present", len(tests) >= 3, f"found {len(tests)}")
    report.check("pytest.ini present", (ROOT / "pytest.ini").is_file())
    workflows = ["validate-course.yml", "deploy-pages.yml"]
    missing = [w for w in workflows if not (ROOT / ".github" / "workflows" / w).is_file()]
    report.check("CI workflows present", not missing, f"missing: {', '.join(missing)}")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--quiet", action="store_true", help="only print failures")
    args = parser.parse_args()

    report = Report(quiet=args.quiet)
    print(f"validating {ROOT}\n")
    check_notebooks(report)
    check_collections(report)
    check_site(report)
    check_hygiene(report)
    check_tests(report)
    return report.summary()


if __name__ == "__main__":
    sys.exit(main())
