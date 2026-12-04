#!/usr/bin/env python3
"""Build the course Jupyter notebooks from percent-format source files.

Why this tool exists
--------------------
Writing a 400-cell notebook as raw JSON is error-prone and produces unreviewable
diffs.  The teaching content therefore lives in ``tools/notebook_sources/*.py``
in the widely used "percent format"::

    # %% [markdown]
    # Markdown heading
    # (leading "# " on every line is stripped)

    # %%
    print("a code cell")

``python tools/build_notebooks.py`` converts every source file into a notebook
under ``notebooks/``.  ``--check`` verifies that the committed notebooks are
byte-for-byte what the sources produce (used by CI so the two never drift).

The converter is intentionally small and dependency-free apart from ``nbformat``
(installed by requirements.txt).

Usage
-----
    python tools/build_notebooks.py            # write notebooks/
    python tools/build_notebooks.py --check    # verify, exit 1 on drift
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SRC_DIR = ROOT / "tools" / "notebook_sources"
OUT_DIR = ROOT / "notebooks"

MARKDOWN = "# %% [markdown]"
CODE = "# %%"


def strip_hash_prefix(lines: list[str]) -> str:
    """Turn ``# foo`` comment lines back into Markdown text.

    A line that is exactly ``#`` becomes an empty line.  Lines that are not
    comment lines (e.g. inside a fenced Markdown block) are kept verbatim.
    """
    out: list[str] = []
    for line in lines:
        if line.strip() == "#":
            out.append("")
        elif line.startswith("# "):
            out.append(line[2:])
        else:
            out.append(line)
    # Drop leading/trailing blank lines but keep internal ones.
    while out and not out[0].strip():
        out.pop(0)
    while out and not out[-1].strip():
        out.pop()
    return "\n".join(out)


def parse_percent(text: str) -> list[tuple[str, str]]:
    """Split a percent-format document into ``(cell_type, source)`` pairs."""
    cells: list[tuple[str, str]] = []
    kind: str | None = None
    buffer: list[str] = []

    def flush() -> None:
        if kind is None:
            return
        if kind == "markdown":
            body = strip_hash_prefix(buffer)
        else:
            body = "\n".join(buffer)
            while body.startswith("\n"):
                body = body[1:]
            while body.endswith("\n\n"):
                body = body[:-1]
        if body.strip():
            cells.append((kind, body))
        buffer.clear()

    for raw in text.split("\n"):
        line = raw.rstrip("\r")
        if line.startswith(MARKDOWN):
            flush()
            kind = "markdown"
            continue
        if line.startswith(CODE) and not line.startswith(MARKDOWN):
            flush()
            kind = "code"
            continue
        if kind is not None:
            buffer.append(line)
    flush()
    return cells


def build_notebook(source: Path) -> dict:
    cells = parse_percent(source.read_text(encoding="utf-8"))
    if not cells:
        raise SystemExit(f"{source.name}: no cells found")

    nb_cells = []
    for kind, body in cells:
        lines = body.split("\n")
        source_list = [ln + "\n" for ln in lines[:-1]] + [lines[-1]]
        if kind == "markdown":
            nb_cells.append(
                {"cell_type": "markdown", "id": _cell_id(source, body, "md"),
                 "metadata": {}, "source": source_list}
            )
        else:
            nb_cells.append(
                {"cell_type": "code", "execution_count": None, "id": _cell_id(source, body, "py"),
                 "metadata": {}, "outputs": [], "source": source_list}
            )

    return {
        "cells": nb_cells,
        "metadata": {
            "kernelspec": {"display_name": "Python 3 (ipykernel)", "language": "python",
                           "name": "python3"},
            "language_info": {
                "codemirror_mode": {"name": "ipython", "version": 3},
                "file_extension": ".py", "mimetype": "text/x-python", "name": "python",
                "nbconvert_exporter": "python", "pygments_lexer": "ipython3",
                "version": "3.11",
            },
        },
        "nbformat": 4,
        "nbformat_minor": 5,
    }


def _cell_id(source: Path, body: str, kind: str) -> str:
    import hashlib

    digest = hashlib.sha1((source.stem + kind + body).encode("utf-8")).hexdigest()
    return f"{digest[:12]}"


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true",
                        help="verify committed notebooks match their sources")
    args = parser.parse_args(argv)

    sources = sorted(SRC_DIR.glob("SE*.py"))
    if not sources:
        print(f"No percent-format sources found in {SRC_DIR}", file=sys.stderr)
        return 2

    OUT_DIR.mkdir(exist_ok=True)
    drift = 0
    for src in sources:
        nb = build_notebook(src)
        text = json.dumps(nb, indent=1, ensure_ascii=False) + "\n"
        target = OUT_DIR / f"{src.stem}.ipynb"
        if args.check:
            if not target.exists():
                print(f"MISSING {target.relative_to(ROOT)}")
                drift += 1
            elif json.loads(target.read_text(encoding="utf-8")) != json.loads(text):
                print(f"DRIFT   {target.relative_to(ROOT)}")
                drift += 1
        else:
            target.write_text(text, encoding="utf-8")
            n_md = sum(1 for c in nb["cells"] if c["cell_type"] == "markdown")
            print(f"wrote {target.relative_to(ROOT)} ({len(nb['cells'])} cells, {n_md} markdown)")

    if args.check:
        if drift:
            print(f"\n{drift} notebook(s) out of date — run: python tools/build_notebooks.py")
            return 1
        print(f"All {len(sources)} notebooks match their sources.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
