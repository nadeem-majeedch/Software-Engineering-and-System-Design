# Phase 7 — Capstone Security and Correctness Audit

Independent review of `projects/capstone/` (reference API, demo, brief, four ADRs). Every claim
below was produced by a probe run in this workspace; the probe scripts lived outside the
repository (`%TEMP%/seaudit-tests/`) so the audit could not contaminate what it measured.

**Method.** Two kinds of evidence: (a) reading `app.py` line by line against its ADRs; (b) executing
probes — `TestClient` sequences for the API contract, direct `sqlite3` calls for schema facts,
`jwt.encode` for forged tokens, and an eight-thread enrolment race. Where a probe found a defect,
the fix is described and the post-fix measurement given. Full defect list:
[PHASE_7_REMEDIATION_LOG.md](PHASE_7_REMEDIATION_LOG.md).

## 1. Authentication

| Property | Required | Measured | Verdict |
|---|---|---|---|
| Password hashing | secure KDF | `hashlib.scrypt`, n=2¹⁴, r=8, p=1, dklen=32, `scrypt$salt$digest` | PASS |
| Salt | per-password, random | two hashes of the same password differ | PASS |
| Plaintext storage | never | hash string does not contain the password | PASS |
| Verification | constant-time | `secrets.compare_digest` | PASS |
| Signing secret | not hardcoded | `os.environ["CAPSTONE_SECRET"]` or `secrets.token_hex(32)` | PASS |
| Token expiry | enforced | `exp` claim, TTL 3600 s; expired token → 401 | PASS |
| Algorithm pinning | fixed | `jwt.decode(..., algorithms=["HS256"])`; `alg: none` → 401 | PASS |
| Forged signature | rejected | token signed with another key → 401 | PASS |
| Claims | minimal | `sub`, `role`, `iat`, `exp` only | PASS |
| Lifetime | reasonable | 1 h, no refresh (documented) | PASS with note |

Measured output after the fixes:

```text
token-expired      rejected: HTTPException invalid token: Signature has expired
token-wrong-secret rejected: invalid token: Signature verification failed
token-alg-none     rejected: invalid token: The specified alg value is not allowed
pw-salt-per-hash   distinct salts
```

**Residual (Low).** The 401 body echoes the PyJWT message. Teaching-useful, mild information
leakage; accepted and documented.

**Residual (Low, documented).** The secret is per-process when `CAPSTONE_SECRET` is unset, so
tokens do not survive a restart and would not verify across the two workers the deployment
diagram shows. The README's "what the reference does not do" list covers revocation and refresh;
the multi-worker interaction is now named in KNOWN_LIMITATIONS.

## 2. Authorisation

Authorisation is checked separately from authentication in every handler, and each check has a
test:

| Action | Rule | Measured |
|---|---|---|
| Enrol | students only | faculty token → `403` |
| Drop | own enrolment, or any as faculty | other student's token → `403` |
| Grade | faculty only | student token → `403` |
| Read audit trail | faculty only | student → `403` |
| Register with `role` | rejected | `422` (`extra="forbid"`) |

Role comes from the token, not from the request body, and self-registration always writes
`role='student'` — the mass-assignment demonstration in SE08/SE13 is real, not staged.

**Residual (Medium, documented).** Role is read from the token only, so a role change is not
noticed until the token expires (≤ 1 h). Acceptable for the milestone; a production system needs
a revocation list or a role-version claim. This is now in KNOWN_LIMITATIONS.

## 3. Enrolment and capacity

| Property | Measured before | Measured after |
|---|---|---|
| Duplicate active enrolment | `409` (partial unique index) | `409` |
| Re-enrol after drop | `201` | `201` |
| Enrolment limit (6 active) | enforced | enforced, inside the same statement |
| Concurrent oversell, capacity 2, 6 threads | **3 accepted** | **2 accepted, 4 × 409** |
| Concurrent load, 8 threads | **`sqlite3.InterfaceError`** | no errors, 2 × 201 / 6 × 409 |

Two defects were found and fixed (items 1 and 2 of the remediation log). Both fixes are pinned by
`tests/test_capstone.py`.

**Honest statement about transactions.** The reference does not use an explicit
`BEGIN … COMMIT` around the rule. It uses one statement whose `WHERE` clause contains the
predicate, which is atomic in SQLite; and it serialises statements on its single connection with a
lock, because the Python driver forbids concurrent use of one connection. ADR-002 now says this
instead of claiming a transaction it never opened. A PostgreSQL port would use per-request
connections and `SELECT … FOR UPDATE` or the same conditional insert.

## 4. Grades and audit trail

| Property | Measured | Verdict |
|---|---|---|
| Unauthorised grade write | `403`, no row written | PASS |
| Letter validation | regex `^[ABCDF]$`, plus a `CHECK` constraint | PASS |
| Every change audited | insert into `grade_audit` with old and new value, actor, timestamp | PASS |
| Audit append-only | no `UPDATE`/`DELETE` against `grade_audit` anywhere in the codebase | PASS |
| Audit readable by faculty | `GET /api/v1/audit/{id}` → rows ordered by `audit_id` | PASS |
| Failed write leaves consistent state | grading rolls back on error; audit row and grade share one commit | PASS |
| Grading a withdrawn enrolment | **was `200`**, now `409` | Fixed |

`GET /api/v1/audit/{unknown-id}` returns `200 []`, which is the correct empty-list answer rather
than a 404; noted as intentional.

## 5. GPA and transcript — independently computed

Eight cases were computed by hand and compared with `gpa()`:

| Credits and letters | Expected | Measured |
|---|---|---|
| 3·A | 4.00 | 4.00 |
| 3·A, 3·B | 3.50 | 3.50 |
| 4·A, 1·F | 3.20 | 3.20 |
| 3·B, 3·C, 4·A | 3.10 | 3.10 |
| 1·A, 2·B | 3.33 (10/3, half-up) | 3.33 |
| 3·D, 3·F | 0.50 | 0.50 |
| none | 0.00 | 0.00 |
| 3·A, 3·A, 3·A | 4.00 | 4.00 |

Credit weighting is correct (`sum(credits × points) / sum(credits)`, `Decimal`, half-up), the
empty transcript returns `"0.00"` rather than raising, and an invalid letter cannot reach the
table. **One defect found:** the transcript filtered to active enrolments, so a graded course
disappeared (and the GPA fell to 0.00) once the enrolment was dropped; fixed and pinned by two
tests.

## 6. Database design

| Aspect | Finding |
|---|---|
| Primary keys | `account.email`, `section.section_id`, `enrolment.enrolment_id`, `grade.enrolment_id` (1:1 with enrolment), `grade_audit.audit_id` — sound |
| Foreign keys | declared but **unenforced** (`PRAGMA foreign_keys → 0`); fixed with `PRAGMA foreign_keys = ON` per connection |
| Unique constraints | partial unique index on `(student_id, section_id) WHERE status='active'` — correct and load-bearing; `account.subject` **was not unique**, now is |
| Check constraints | none originally; now `role`, `status`, `letter`, `credits > 0`, `capacity > 0` |
| Indexes | the partial unique index is the only one; adequate for this size, and noted as the point where a roster query would need one |
| Soft delete | `status='dropped'`, history retained; every "current" query must filter, which is documented in ADR-003 and now covered by tests |
| Isolation | SQLite serialised writes; the conditional insert does not depend on a stronger level |
| Initialisation | `CREATE TABLE` + seed on import; no migration tool, stated in the README |

## 7. The four ADRs

| ADR | Context | Alternatives | Decision | Trade-offs | Matches code |
|---|---|---|---|---|---|
| 001 Layering | yes | 2, with reasons | yes | 3 negative consequences | **No** — the reference is one module; a scope note now says so |
| 002 Capacity in the transaction | yes | 3 | yes | 3, incl. isolation caveat | **Was no**, now yes after the amendment |
| 003 Soft delete + partial index | yes | 3 | yes | 3 | Yes — index is exactly as described |
| 004 Outbox | yes | 3 | yes | 3 | **No**, and it says so: status is "Proposed — specified here, not implemented" |

ADR-004 is the one place the prompt warned about: the outbox is **specified, not operational**.
The ADR says so in its status line, the README says so in §7, the deployment diagram labels the
worker "(planned, M4)", and the saga diagram's note attributes durability to the outbox. That last
point is the only place where a reader could infer it exists; it is a diagram note about the
target design, and it is consistent with the ADR's status.

## 8. What this audit did not do

- No penetration test, no dependency-vulnerability scan (`pip-audit` is not installed), no TLS or
  CORS review — the reference ships neither.
- No load test beyond eight threads on one process; NFR-1's 2 000 concurrent students is a
  requirement in the brief, not a measurement (and cannot be, on SQLite in memory).
- No review of student submissions (there are none).
