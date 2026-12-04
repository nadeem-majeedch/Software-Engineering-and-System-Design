#!/usr/bin/env python3
"""Execute every course notebook in a fresh kernel and report results.

This is the notebook half of the course quality gate. It distinguishes:

* ``PASS`` — the notebook executed with no cell raising an exception.
* ``FAIL`` — a cell raised; the exception and the cell's first lines are reported.

Outputs are **not** written back into the repository: notebooks stay output-free so
diffs remain reviewable and no stale output can mislead a student.

Kernel selection
----------------
The default kernel name is ``se-course`` (created by::

    python -m ipykernel install --user --name se-course --display-name "Python (SE course)"

from the virtual environment that has ``requirements.txt`` + ``requirements-dev.txt``
installed). This matters because Modules 07–13 import FastAPI, SQLAlchemy and
PyJWT, which are not in a bare interpreter. If that kernel is missing the runner
falls back to ``python3`` and says so, so a failure is interpretable rather than
mysterious.

Usage
-----
    python tools/run_notebooks.py                 # all notebooks
    python tools/run_notebooks.py SE06 SE07       # only matching files
    python tools/run_notebooks.py --kernel python3
    python tools/run_notebooks.py --timeout 900
"""
from __future__ import annotations

import argparse
import json
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
NB_DIR = ROOT / "notebooks"


def available_kernels() -> set[str]:
    try:
        out = subprocess.run([sys.executable, "-m", "jupyter", "kernelspec", "list", "--json"],
                             capture_output=True, text=True, timeout=60)
        if out.returncode != 0:
            return set()
        return set(json.loads(out.stdout).get("kernelspecs", {}))
    except Exception:  # noqa: BLE001 - kernel discovery is best effort
        return set()


def run_one(path: Path, timeout: int, kernel: str) -> tuple[bool, str]:
    import nbformat
    from nbclient import NotebookClient

    try:
        nb = nbformat.read(path, as_version=4)
        nbformat.validate(nb)
    except Exception as exc:  # noqa: BLE001 - report any structural problem
        return False, f"invalid notebook: {exc}"

    client = NotebookClient(
        nb,
        timeout=timeout,
        kernel_name=kernel,
        allow_errors=False,
        resources={"metadata": {"path": str(path.parent)}},
    )
    try:
        client.execute()
    except Exception as exc:  # noqa: BLE001 - we want the message
        text = str(exc)
        # Keep the error type + last few lines, which is where the cause lives.
        lines = [ln for ln in text.splitlines() if ln.strip()]
        tail = " | ".join(lines[-4:])[:900]
        return False, tail
    return True, "ok"


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("patterns", nargs="*", help="substring filters, e.g. SE06")
    ap.add_argument("--timeout", type=int, default=900, help="per-notebook seconds")
    ap.add_argument("--kernel", default=None, help="kernel name (default: se-course)")
    args = ap.parse_args(argv)

    notebooks = sorted(NB_DIR.glob("SE*.ipynb"))
    if args.patterns:
        notebooks = [p for p in notebooks if any(pat in p.name for pat in args.patterns)]
    if not notebooks:
        print("No notebooks matched.", file=sys.stderr)
        return 2

    kernels = available_kernels()
    kernel = args.kernel
    if kernel is None:
        kernel = "se-course" if "se-course" in kernels else "python3"
        if kernel != "se-course":
            print("NOTE: kernel 'se-course' not found — falling back to 'python3'.\n"
                  "      Modules 07-13 need FastAPI/SQLAlchemy/PyJWT; create the kernel with:\n"
                  "      python -m ipykernel install --user --name se-course\n")

    failures = 0
    print(f"Executing {len(notebooks)} notebook(s) with kernel '{kernel}' from {NB_DIR}\n")
    for path in notebooks:
        started = time.perf_counter()
        ok, detail = run_one(path, args.timeout, kernel)
        elapsed = time.perf_counter() - started
        print(f"[{'PASS' if ok else 'FAIL'}] {path.name:<52} {elapsed:6.1f}s")
        if not ok:
            failures += 1
            print(f"       {detail}")
    print()
    print(f"{len(notebooks) - failures}/{len(notebooks)} notebooks executed successfully.")
    return 0 if failures == 0 else 1


if __name__ == "__main__":
    raise SystemExit(main())
