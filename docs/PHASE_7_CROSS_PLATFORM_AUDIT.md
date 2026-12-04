# Phase 7 — Cross-Platform Audit

The implementation phase executed the notebooks on Windows only and said so. This audit ran the
whole suite on a second operating system and found a defect that Windows alone could never expose.

## 1. Environments available

| Environment | Available | Used |
|---|---|---|
| Windows 11 (Git Bash), Python 3.14.7 in `.venv` | yes | full suite |
| WSL 2 — Ubuntu, Python 3.12.3 (the version CI pins) | yes | full suite |
| Docker | CLI present, **daemon not running** | not used |
| macOS | no | not used |

WSL had no `python3-venv` package and installing it would need `sudo`, so the virtual environment
was bootstrapped without one:

```bash
python3 -m venv --without-pip /tmp/se2-venv
curl -fsSL https://bootstrap.pypa.io/get-pip.py -o /tmp/get-pip.py
/tmp/se2-venv/bin/python /tmp/get-pip.py
/tmp/se2-venv/bin/pip install -r requirements.txt -r requirements-dev.txt
```

Nothing was installed system-wide and nothing outside `/tmp` was modified.

## 2. Results

| Check | Command | Windows 3.14 | Linux 3.12 |
|---|---|---|---|
| Dependencies install from `requirements*.txt` | `pip install -r …` | OK (pre-existing) | **OK** |
| Notebooks match sources | `python tools/build_notebooks.py --check` | PASS | **PASS** (rc=0) |
| Repository validator | `python tools/validate_course.py` | 27/27 PASS | **PASS** (rc=0) |
| Test suite | `python -m pytest` | 103 passed | **PASS** (rc=0) |
| Documentation | `python -m mkdocs build --strict` | PASS | **PASS** (rc=0) |
| Capstone demonstration | `python -m projects.capstone.demo` | PASS | **PASS** (rc=0) |
| Notebook execution | `python tools/run_notebooks.py` | 13/13 | **12/13, then 13/13 after the fix** |

### The one failure

```text
[FAIL] SE04_Design_Patterns.ipynb                            2.2s
       … return lambda sub: (sub * rate).quantize(D("0.01")) | NameError: name 'Decimal_rate' is not defined
12/13 notebooks executed successfully.
```

**Cause.** SE04 contained `def regional_tax(rate: Decimal_rate)` — a typo for `Decimal`, hidden
behind `# type: ignore[name-defined]`. Python evaluates annotations when the function is defined
(unless `from __future__ import annotations`), so the cell raises `NameError` on 3.12.

**Why Windows passed it.** The Windows virtual environment runs **Python 3.14**, where PEP 649
defers annotation evaluation. The same file therefore passes on a version the project does not
target and fails on the version CI pins (`python-version: "3.12"`). A Windows-only audit could not
have found this; it is the strongest argument in this repository for running CI on Linux as written.

**Fix.** `rate: D`; notebook regenerated. Re-verified: `[PASS] SE04` on **both** platforms, and the
full 13/13 on Linux.

## 3. Portability review beyond execution

| Concern | Finding |
|---|---|
| Path separators | `pathlib` throughout tooling; no `os.sep` string building. Notebooks use `pathlib` and `tempfile` |
| Encodings | all file reads/writes pass `encoding="utf-8"`; an explicit `-Dfile.encoding=UTF-8` was needed only for PlantUML, which is not part of the course |
| Case sensitivity | file references in Markdown match on-disk case; a case-insensitive Windows filesystem would hide a mistake, and Linux did not report a broken link |
| Shell commands | no shell commands in the course code; tools are invoked as `python tools/x.py` |
| Environment variables | only `CAPSTONE_SECRET` and `CAPSTONE_FACULTY_PASSWORD`, both optional with documented defaults |
| Database paths | SQLite `:memory:` only — no filesystem path to diverge |
| Dependency compatibility | identical wheels resolved on both platforms from the same pins |
| Locale | no locale-dependent formatting in the course code (money uses `Decimal` and explicit quantisation) |

## 4. Residual gaps

- **No macOS run.** Between the two platforms exercised, the remaining macOS-specific risks are
  small (same POSIX semantics as Linux mostly) but unmeasured.
- **No container run.** Docker is installed but its daemon is not running, and starting a Linux
  container would duplicate the WSL result.
- **WSL vs native Linux.** WSL2 is a real Linux kernel, so the notebook/CI behaviour is
  representative; a native-CI run is still the only way to confirm the GitHub runner itself.
- **Notebook execution was headless** (`nbclient`), not through the JupyterLab UI, on both platforms.

## 5. Verdict for this area

Cross-platform reproducibility is **verified for Windows and Linux**, with one defect found and
fixed, and remains **unverified for macOS and for GitHub's own runners**.
