#!/usr/bin/env python3
"""Developer helper: execute one notebook and dump its stream outputs.

Used while authoring the course to compare real output against the documented
"Expected output" blocks. Not part of the student-facing toolchain, but harmless
and documented so the workflow is reproducible.

    ./.venv/Scripts/python.exe tools/dev_check_nb.py SE07
"""
from __future__ import annotations

import sys
from pathlib import Path

import nbformat
from nbclient import NotebookClient

ROOT = Path(__file__).resolve().parents[1]


def main() -> int:
    pattern = sys.argv[1] if len(sys.argv) > 1 else ""
    paths = [p for p in sorted((ROOT / "notebooks").glob("SE*.ipynb")) if pattern in p.name]
    for path in paths:
        nb = nbformat.read(path, as_version=4)
        print("=" * 70)
        print(path.name)
        try:
            NotebookClient(nb, timeout=600, kernel_name="se-course").execute()
        except Exception as exc:  # noqa: BLE001
            print("FAIL:", str(exc).splitlines()[-1][:300])
            continue
        print("PASS")
        for cell in nb.cells:
            if cell.cell_type != "code":
                continue
            for out in cell.get("outputs", []):
                if out.output_type == "stream":
                    print("-" * 40)
                    print(out.text.rstrip()[:900])
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
