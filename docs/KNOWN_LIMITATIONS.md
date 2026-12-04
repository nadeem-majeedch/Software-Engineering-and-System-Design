# Known Limitations

This file exists so nobody discovers a limitation during teaching. Each entry states the
limitation, why it exists, and what the workaround is.

## Verification gaps (things not checked)

| Limitation | Why | Consequence | Workaround / next step |
|---|---|---|---|
| PlantUML sources never rendered | No Java/PlantUML runtime in the build environment | A diagram may fail to parse | Render with `java -jar plantuml.jar diagrams/plantuml/*.puml` before publishing; add it to CI |
| GitHub Actions never ran | The repository was not pushed | A workflow step could fail on GitHub for environment reasons | Push a branch, watch `validate-course.yml`, fix what fails |
| GitHub Pages never enabled | Deployment was out of scope | `deploy-pages.yml` is unproven | Enable Pages with "GitHub Actions" as the source, then run it |
| Notebooks executed on Windows only | Development machine | Path handling on Linux is unproven (CI would cover it, but has not run) | Run `run_notebooks.py` on Linux/macOS once |
| Notebook text outputs not auto-diffed | They are prose, not assertions | A future code edit could leave a stale output | Compare the printed values manually, or promote key values to asserts |
| Site not reviewed in a browser | Build and link checks only | Visual/layout issues unseen | Open `mkdocs serve` and read a few pages |
| Timing estimates unmeasured | No cohort taught yet | "8 study hours per module" may be optimistic | Measure with a first cohort and adjust |

## Technical limitations of the teaching material

### Deliberately simplified

| Simplification | Where | Why | What a production system needs |
|---|---|---|---|
| SQLite in memory | SE08, SE09, SE13, capstone | Zero installation; the SQL is portable | PostgreSQL, migrations, connection pooling |
| JWT with a per-process secret | SE08, SE13, capstone | Demonstrates the mechanism without a KMS | Key management, rotation, `kid`, revocation |
| No refresh tokens or revocation | SE08, SE13 | Out of scope for the module | Short access tokens + refresh, denylist or version claim |
| In-process observer instead of a queue | SE13, capstone | Keeps the notebook dependency-free | Durable queue, outbox (ADR-004) |
| `sleep`-based failure simulation | SE11, SE12 | Deterministic on any machine | Chaos testing, fault injection |
| Single-node services | SE10, SE11 | Reproducibility | Replicas, load balancer, health checks |
| Rate limiter in process memory | SE12, capstone | Shows the algorithm | Redis/sliding window with a shared counter |
| Naive JSON logging | SE08, capstone | Readability | Structured logs with request ids, central collection |

### Gaps in breadth

| Gap | Status |
|---|---|
| Concurrency primitives in Python (`asyncio`, threads, `GIL`) | Mentioned in SE07/SE12, not taught in depth |
| Database index design and `EXPLAIN` | Introduced in SE12, practised only lightly |
| Kubernetes, Terraform, cloud IAM | Not covered (deliberately: infrastructure-specific, not conceptual) |
| Mobile, front-end and accessibility engineering | Not covered |
| Formal methods, model checking | Mentioned in SE01, not taught |
| GDPR/data-protection detail | Principles only (SE13, SE12); no legal guidance |
| Localisation and internationalisation | Not covered |
| Machine-learning systems | Not covered |

### Security posture of the material

- Credentials in examples are development fixtures (`capstone-demo-password`), overridable by an
  environment variable, and are not secrets. The repository contains no real keys.
- Examples hash passwords with `scrypt` at a low work factor (`n=2**14`) so notebooks run quickly.
  Teaching material should state that a production factor is higher; SE13 says so.
- The REST and FastAPI examples are not hardened: no HTTPS, no CORS policy, no rate limiting, no
  dependency auditing. They are teaching references, not deployable services.
- No real student, patient or customer data is included. The capstone brief explicitly forbids it.

### Content risks

| Risk | Mitigation in place | Residual |
|---|---|---|
| Framework drift (FastAPI/Pydantic change quickly) | Versions pinned in `requirements*.txt`; examples tested | Instructions may age; check versions before reuse |
| Library drift (`PyJWT`, `nbclient`) | Pinned | Same |
| Links in "further reading" rot | Mostly canonical books and specifications | Some URLs may 404 over time |
| Claimed outputs becoming wrong after an edit | Notebooks re-executed; expected outputs written from real runs | No automated diff (see above) |
| Assessment marks not summing to 100 | Verified by hand for exam and rubric | No automated check |
| Quiz answer keys wrong | Reviewed for reasoning | No automated check |

## Operational limitations

- **Language:** English only.
- **Accessibility:** text-first and diagram captions are provided, but no formal WCAG audit was
  performed; colour contrast of the custom CSS was not measured.
- **Size:** the repository is intentionally large (13 notebooks). Cloning it for a one-week
  workshop would carry unused material; extract the modules you need.
- **Licensing:** MIT for the course text and code; third-party names and trademarks remain their
  owners'. The LICENSE file notes that the copyright holder must confirm the name before
  publication.

## Added by the Phase 7 audit (2026-12-04)

These were found and, where possible, fixed during the independent final audit. See
[PHASE_7_FINAL_AUDIT_REPORT.md](PHASE_7_FINAL_AUDIT_REPORT.md) and
[PHASE_7_REMEDIATION_LOG.md](PHASE_7_REMEDIATION_LOG.md).

| Limitation | Why it remains | Workaround |
|---|---|---|
| Capstone token errors echo the JWT message (`invalid token: Signature has expired`) | Useful in teaching, mild information leakage | Return a fixed string in a production system |
| Capstone signing secret is per-process unless `CAPSTONE_SECRET` is set | No key management in a teaching kit | Set the variable before running more than one worker |
| Capstone roles are read from the token only | No revocation list or role-version claim | Accept a 1-hour staleness, or re-issue tokens |
| Capstone serialises its SQLite connection with a lock | The Python driver forbids concurrent use of one connection; an in-memory database cannot have per-request connections | Use PostgreSQL with per-request connections in production (ADR-002 states this) |
| Two PlantUML inaccuracies: sequence messages 5/7/10 cross the repository lifeline; the audit is modelled off `Grade` while its FK points at the enrolment | Diagram meaning is unaffected; the audit does not re-style diagrams | One-line edits in `diagrams/plantuml/` |
| SE05's use-case diagram is a Mermaid flowchart | Mermaid has no use-case notation | The PlantUML use-case source is the formal version |
| PlantUML diagrams are not published on the site | They render only where a Java toolchain exists | Render them in CI into `docs/assets/diagrams/` |
| Notebook "Expected output" blocks are not diffed automatically | They are prose, captured from real runs | Promote key values to assertions |
| macOS and phone-width layouts untested | No environment available in the audit | Run `run_notebooks.py` on macOS once; check one page at 380 px |

Also worth knowing: `mkdocs build --strict` does **not** warn when `extra_css` points outside
`docs_dir`. Every page then links a stylesheet that 404s — which is exactly what happened here until
the audit. If you add theme assets, put them under `docs/assets/`.

## How to report a problem

Open an issue using the template in `CONTRIBUTING.md`, stating the module, the section number, the
command you ran, and the exact output. A limitation that is documented here is not a bug; one that
is not documented probably is.
