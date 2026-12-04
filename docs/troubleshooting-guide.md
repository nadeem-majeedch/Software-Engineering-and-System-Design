# Troubleshooting Guide

Ordered by symptom. Each entry: what you see, why it happens, what to do.

## 1. Environment and installation

| Symptom | Cause | Fix |
|---|---|---|
| `ModuleNotFoundError: fastapi` (or `pydantic`, `jwt`) | installed into the system Python, not the venv | activate the venv, then `pip install -r requirements.txt`; check `which python` points inside `.venv` |
| `pip install` fails on `pydantic-core` | Python too new/old for a wheel | use Python 3.10–3.12; upgrade pip first |
| `jupyter: command not found` | Jupyter not installed in the venv | `pip install -r requirements-dev.txt` |
| Notebook kernel missing / "dead kernel" | kernel not registered, or wrong interpreter | `python -m ipykernel install --user --name se-course`, then select that kernel |
| `ImportError: cannot import name 'ConfigDict'` | Pydantic v1 installed | `pip install "pydantic>=2"` |
| Code works in terminal, fails in notebook | different interpreter | `import sys; print(sys.executable)` in both |

**Always check `sys.executable` first.** Most "impossible" bugs are the wrong Python.

## 2. Notebook execution

| Symptom | Cause | Fix |
|---|---|---|
| `NameError` on a variable defined earlier | cell order changed / kernel restarted | Kernel → Restart & Run All |
| Output differs from the documented block | stale kernel state, different library version | fresh kernel; compare versions with `pip freeze` |
| Hangs on a cell with a server | a blocking `uvicorn.run()` in a notebook | never call `uvicorn.run` in a notebook; use `TestClient` (Module 08/13 pattern) |
| `RuntimeWarning: Proactor event loop ... zmq` | Windows + asyncio + ZeroMQ | harmless; ignore |
| `[IPKernelApp] WARNING | Kernel is running over TCP without encryption` | local kernel transport | harmless for local use |
| `StarletteDeprecationWarning: Using httpx with starlette.testclient` | dependency deprecation | harmless; functionality unaffected |
| Notebook takes minutes | heavy computation or many passwords hashed | expected for SE06/SE08/SE13; reduce sample sizes if needed |

## 3. Building and validating

| Symptom | Cause | Fix |
|---|---|---|
| `build_notebooks.py --check` fails | notebook edited by hand or source changed | run `python tools/build_notebooks.py` and commit the result |
| `validate_course.py` reports a missing section | a heading was renamed | restore the standard section heading in the source |
| `validate_course.py` reports a "secret" | a string matches the secret patterns | replace with an obvious placeholder; real secrets never belong in the repo |
| `mkdocs build --strict` fails on a nav entry | page path wrong or page missing | fix `mkdocs.yml` or create the page |
| MkDocs warns "documentation file not in nav" | unlisted page | add to nav or to `not_in_nav` |
| Mermaid diagram not rendering | renderer not enabled | check `markdown_extensions` includes `pymdownx.superfences` with the mermaid custom fence |

## 4. API and HTTP examples

| Symptom | Cause | Fix |
|---|---|---|
| `Address already in use` | port 8000 occupied | `uvicorn ... --port 8001` |
| `curl` returns 401 on every call | missing/malformed `Authorization` header | `-H "Authorization: Bearer $TOKEN"`; check the token is not expired |
| 422 on a valid-looking payload | extra field, wrong type, or `extra="forbid"` | read the `detail` array: it names the field and reason |
| 307 redirect on `POST` | path missing a trailing slash | call the exact path from `/docs` |
| Browser request blocked by CORS | origin not allow-listed | add the dev origin to `CORSMiddleware`, never `*` with credentials |
| `sqlite3.ProgrammingError: SQLite objects created in a thread...` | connection used across threads (TestClient threadpool) | `check_same_thread=False` for an in-memory demo, or a per-request session |
| `sqlite3.IntegrityError: UNIQUE constraint failed` | duplicate insert | catch it and map to a domain `Conflict` (409), do not return 500 |

## 5. Testing

| Symptom | Cause | Fix |
|---|---|---|
| Test passes alone, fails in the suite | shared mutable fixture / global state | make fixtures function-scoped; no module-level mutable data |
| Works locally, fails in CI | hidden dependency (file, clock, network, locale) | inject the clock; use `tmp_path`; never call the network |
| `fixture 'x' not found` | fixture in another file without a conftest | move it to `tests/conftest.py` |
| Coverage 100 % but bugs remain | assertions missing | measure mutation score, or review assertions manually |
| Test order matters | state leaking via a module-level object | fresh object per test |
| `pytest` collects nothing | file not named `test_*.py`, or class not `Test*` | rename |

## 6. Design and modelling questions

| Symptom | Cause | Fix |
|---|---|---|
| "My class does everything" | no responsibility boundary | split by actor (SRP); name who requests each change |
| "I need inheritance to reuse code" | reuse confused with subtyping | composition; inheritance only for true is-a |
| "My pattern code is longer than the original" | pattern applied without a variation point | remove it; patterns are for change, not elegance |
| "Diagram disagrees with code" | diagram not regenerated | keep diagrams as source text and update in the same commit |
| "Tests are hard to write" | design problem, not a testing problem | inject dependencies; move I/O behind ports |

## 7. Performance symptoms

| Symptom | Likely cause | First measurement |
|---|---|---|
| Slow endpoint, low CPU | blocking I/O, pool exhaustion | time each span; check pool wait time |
| Slow endpoint, high CPU | N+1 queries, serialisation, regex | profile with `cProfile`; log query count |
| Latency rises with load then collapses | queueing near saturation | plot latency vs QPS; find the knee |
| Memory grows over time | cache without eviction, unbounded list | heap profile; bound every cache |
| Database "too many connections" | pool per process × replicas | count `max_connections` vs pool × pods |

## 8. Getting help effectively

Include in any report:

1. the exact command you ran;
2. the full traceback (not the last line);
3. `python -V` and `pip freeze | grep -iE "fastapi|pydantic|sqlalchemy|jupyter"`;
4. what you expected and what happened;
5. whether a fresh kernel / clean venv changes it.

A report with those five items is usually resolved in one reply; without them it takes a
week of guessing.
