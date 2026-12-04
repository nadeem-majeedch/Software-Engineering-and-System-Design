# %% [markdown]
# # SE08 — Backend Development with FastAPI
#
# **Software Engineering and System Design · Module 8 of 13 · 10 study hours**
#
# ---
#
# Module 7 designed the contract. This module builds the thing behind it.
#
# A backend is not "an app with routes". It is a set of **layers with one-way
# dependencies**: transport (HTTP) → application (use cases) → domain (rules) →
# infrastructure (database, email, clocks). Each layer has one job, and each can be
# tested without the ones outside it. Almost every "the codebase is unmaintainable"
# story starts with these layers collapsed into a 900-line `routes.py`.
#
# This module builds a **Student Management API** with:
#
# - layered structure and dependency injection,
# - Pydantic models for request/response validation,
# - SQLAlchemy 2.0 persistence with SQLite (Postgres is a one-line change),
# - password hashing with `hashlib.scrypt` and JWT access tokens with PyJWT,
# - role-based authorisation plus ownership checks,
# - a consistent error format,
# - logging with correlation ids,
# - `pytest` tests against a throwaway database.
#
# Everything runs locally with no cloud account and no paid service.

# %% [markdown]
# ## 1. Introduction
#
# FastAPI is used here as a case study in backend engineering, not as a catalogue of
# decorators: request validation, dependency injection, authentication versus
# authorisation, error mapping, persistence boundaries and testability. Each of those
# is a decision you would have to make in any framework.
#
# Work through the examples with the framework's own generated documentation open
# beside you; the module is written so the framework's magic is explained rather than
# admired.
#
# ## 2. Learning Objectives
#
# | # | Objective | Bloom's level |
# |---|---|---|
# | LO8.1 | Structure a FastAPI project into transport, application, domain and infrastructure layers. | Apply |
# | LO8.2 | Model requests/responses with Pydantic v2 and explain validation vs domain invariants. | Apply |
# | LO8.3 | Use SQLAlchemy 2.0 declarative models, sessions and transactions correctly. | Apply |
# | LO8.4 | Implement password hashing and JWT issuance/verification securely. | Apply |
# | LO8.5 | Implement role-based authorisation and ownership checks, and explain why scope alone is insufficient. | Apply / Evaluate |
# | LO8.6 | Manage configuration through environment variables without hard-coded secrets. | Apply |
# | LO8.7 | Write unit and API tests with dependency overrides and an isolated database. | Apply |
# | LO8.8 | Identify the most common backend security failures and how this structure prevents them. | Analyse |

# %% [markdown]
# ## 3. Prerequisites
#
# - Modules 3 (SOLID/DI), 6 (testing), 7 (REST design).
# - `fastapi`, `sqlalchemy`, `pyjwt`, `httpx`, `pytest` — all in `requirements.txt`.
# - **No external database needed.** SQLite runs in-process; the notebook uses
#   `sqlite:///:memory:` with a shared connection so no files are created.

# %% [markdown]
# ## 4. Detailed Conceptual Explanations
#
# ### 4.1 Why layers
#
# | Layer | Knows about | Must not know |
# |---|---|---|
# | Transport (routers) | HTTP, status codes, Pydantic schemas | SQL, business rules |
# | Application (services) | use cases, transactions, domain | HTTP, SQL dialect |
# | Domain (entities, policies) | rules and invariants | anything outside itself |
# | Infrastructure (repositories, gateways) | database, SMTP, clock | business rules |
#
# The dependency rule: **source-code imports point inward**. If `domain/` imports
# `fastapi` or `sqlalchemy`, the rule is broken and the domain becomes untestable
# without a web stack.
#
# The practical test: can you unit-test every business rule with no HTTP client and
# no database? If not, the layers are leaking.
#
# ### 4.2 FastAPI's architecture in one page
#
# - **ASGI app** — an async callable `app(scope, receive, send)`. Uvicorn (or any
#   ASGI server) calls it. This is why FastAPI scales on async I/O.
# - **Routers** — `APIRouter` groups paths with a prefix and tags.
# - **Dependencies** — functions declared with `Depends()`; FastAPI resolves them per
#   request, caches per request, and lets you override them in tests.
# - **Pydantic models** — validate input, serialise output, generate OpenAPI.
# - **Exception handlers** — map domain exceptions to HTTP responses in one place.
# - **Middleware** — wraps every request (CORS, correlation id, timing).
#
# The two features that matter most for maintainability are **dependency overrides**
# (tests) and **automatic OpenAPI** (contracts).
#
# ### 4.3 Pydantic v2 essentials
#
# | Feature | Use |
# |---|---|
# | `Field(min_length=..., pattern=...)` | declarative constraints |
# | `field_validator` | single-field custom rules |
# | `model_validator(mode="after")` | cross-field rules |
# | `ConfigDict(from_attributes=True)` | build from ORM objects |
# | `model_dump(exclude_unset=True)` | PATCH semantics |
# | `SecretStr` | never print secrets in logs/reprs |
#
# **Validation boundaries.** Pydantic answers "is this a well-formed request?".
# Domain rules ("a student may hold at most 6 courses") belong in the service layer
# and produce **409/422 domain errors**, not Pydantic 422s. Mixing them means your
# business rules can only run behind HTTP.
#
# ### 4.4 SQLAlchemy 2.0 essentials
#
# - `DeclarativeBase` + `Mapped[...]` + `mapped_column(...)` — typed ORM models.
# - **Session** = unit of work. `with Session(engine) as s: ...; s.commit()`.
# - **Transactions**: one commit per use case. Do not commit inside repositories
#   called by a service — the service owns the boundary.
# - `select()` for queries (2.0 style) instead of legacy `session.query()`.
# - **N+1 problem**: a lazy relationship accessed in a loop issues one query per row.
#   Fix with `selectinload`/`joinedload`.
# - **Migrations**: `alembic` in real projects. This module uses
#   `Base.metadata.create_all()` for teaching, and says so explicitly.
#
# ### 4.5 Password hashing
#
# Rules that are not negotiable:
#
# 1. **Never store plaintext or reversible encryption.**
# 2. Use a **memory-hard or deliberately slow** KDF: `argon2id` (best), `scrypt`
#    (stdlib, used here), or `bcrypt`/`pbkdf2` with high cost.
# 3. **Per-password salt**, stored with the hash.
# 4. Compare with a **constant-time** function (`hmac.compare_digest`).
# 5. Re-hash on login when the cost parameters change.
#
# `hashlib.scrypt` is used here because it ships with Python (`openssl`-backed), so
# the course has no extra dependency. Argon2id remains the stronger choice when a
# package is acceptable.
#
# ### 4.6 JWT: what it is and what it is not
#
# A JWT is `base64url(header).base64url(payload).signature`. The signature proves the
# token was issued by a holder of the key — nothing more.
#
# | Claim | Meaning | Pitfall |
# |---|---|---|
# | `sub` | subject (user id) | must be validated as a string you control |
# | `exp` | expiry (epoch) | never omit; verify with a small leeway |
# | `iat` | issued at | useful for `max_age` checks |
# | `aud`, `iss` | audience/issuer | **must** be checked in multi-service systems |
# | `scope`/`roles` | authorisation data | stale until expiry — keep TTL short |
#
# Hard rules:
#
# - **Always specify the algorithm** when decoding. `algorithms=["HS256"]`. Accepting
#   `alg: none` or letting the library pick is a known CVE class.
# - **Never put secrets in the payload** — it is only base64, not encrypted.
# - **Keep access tokens short-lived** (5–15 min) and use refresh tokens.
# - **Revocation** requires state (a deny-list or token version per user), because a
#   JWT is valid until it expires.
#
# ### 4.7 Authorisation matrix
#
# | Operation | student | faculty | admin |
# |---|---|---|---|
# | read own profile | ✓ | ✓ | ✓ |
# | read any profile | ✗ | ✓ | ✓ |
# | create student | ✗ | ✗ | ✓ |
# | enter marks | ✗ | ✓ | ✓ |
# | delete student | ✗ | ✗ | ✓ |
#
# Two checks, both required: **role/scope** (may this kind of caller do this?) and
# **ownership** (is this object theirs?). The second is what OWASP calls BOLA and it
# cannot be expressed by a decorator alone — it needs the row.
#
# ### 4.8 Configuration and secrets
#
# - Read from environment variables (`pydantic-settings`), never from code.
# - Provide `.env.example` with **names only**.
# - Fail fast at start-up if a required secret is missing (better than failing at
#   03:00 on the first login).
# - Never log configuration objects that may hold secrets; use `SecretStr`.
# - In production, use the platform's secret store, not a file in the image.
#
# ### 4.9 Error handling
#
# One mapping, in one place:
#
# | Domain exception | HTTP | Body |
# |---|---|---|
# | `NotFound` | 404 | problem details |
# | `Conflict` | 409 | problem details |
# | `ValidationFailed` | 422 | problem details + field errors |
# | `PermissionDenied` | 403 | problem details |
# | `Unauthenticated` | 401 | problem details + `WWW-Authenticate` |
# | anything else | 500 | generic message, full traceback in logs only |
#
# **Never** leak stack traces or SQL to clients: they are an information disclosure
# vulnerability and useless to the client anyway.
#
# ### 4.10 Logging and observability
#
# - **Structured** (JSON) logs in production; human-readable locally.
# - **Correlation id** per request, echoed in the response header and every log line.
# - Log *events with context*, not sentences: `{"event": "login_failed",
#   "user": "...", "ip": "...", "request_id": "..."}`.
# - **Never log** passwords, tokens, full card numbers, or entire request bodies.
# - Log the *outcome* of security decisions; these lines are what incident response
#   needs.
#
# ### 4.11 Backend security checklist
#
# | Risk | Control in this module |
# |---|---|
# | SQL injection | ORM/parameterised queries only |
# | Broken object-level authorisation | ownership check in the service |
# | Mass assignment | explicit Pydantic input models, never `**request.json()` into a model |
# | Weak password storage | `scrypt` with per-password salt, constant-time compare |
# | JWT confusion | explicit `algorithms=[...]`, `exp` required |
# | Excessive data exposure | separate `Out` models; never return the ORM object |
# | Missing rate limiting | token bucket at the gateway (Module 7/10) |
# | Verbose errors | generic 500 + correlated log |
# | Unvalidated redirects/SSRF | out of scope here; URL allow-lists if added |
#
# ### 4.12 Testing a layered backend
#
# Three tiers, mapped to Module 6:
#
# 1. **Domain unit tests** — no I/O at all.
# 2. **Service tests** — real repository over SQLite in memory.
# 3. **API tests** — `TestClient` with `app.dependency_overrides` swapping the
#    session factory and the caller.
#
# The third tier proves routing, status codes and serialisation; it must **not** be
# the only tier, or every test costs a full stack.

# %% [markdown]
# ## 5. Real-World Examples
#
# - **Authentication incidents** — the 2018 "JWT `alg: none`" wave and the 2022
#   token-confusion attacks both exploited libraries that did not pin the algorithm.
# - **BOLA at scale** — a ride-sharing API once let any authenticated user read any
#   trip receipt by changing an id; the fix was an ownership filter in the repository
#   query, not a decorator.
# - **N+1 outages** — a dashboard endpoint issuing 500 queries per request took a
#   database down under modest traffic; `selectinload` reduced it to 3.
# - **Secret leakage** — `.env` committed to a public repo; keys rotated within minutes
#   of the GitHub secret-scanning alert, but the lesson is that `.gitignore` is a
#   security control.
# - **Migration accidents** — `create_all()` in production silently does nothing when
#   a column changes; Alembic exists for exactly this reason.

# %% [markdown]
# ## 6. Diagrams and Visualizations
#
# ### 6.1 Layer and dependency direction
#
# ```mermaid
# flowchart TD
#     HTTP["routers/ (transport)<br/>HTTP, status codes, schemas"] --> SVC
#     SVC["services/ (application)<br/>use cases, transactions"] --> DOM
#     DOM["domain/ (entities, policies)<br/>rules, invariants"]
#     SVC --> PORTS{{"ports<br/>Repository, Hasher, Clock"}}
#     INFRA["infrastructure/<br/>SQLAlchemy, scrypt, system clock"] -.implements.-> PORTS
#     style DOM fill:#d8f3dc
#     style PORTS fill:#fff3b0
# ```
#
# The dashed arrow is the inversion: infrastructure points at the ports it
# implements, so the domain never imports SQLAlchemy.
#
# ### 6.2 Request path with dependencies
#
# ```mermaid
# sequenceDiagram
#     participant C as Client
#     participant R as Router
#     participant D as Dependencies
#     participant S as Service
#     participant Repo as Repository
#     participant DB as SQLite
#     C->>R: POST /auth/login
#     R->>D: get_session(), get_hasher()
#     D-->>R: Session, ScryptHasher
#     R->>S: authenticate(email, password)
#     S->>Repo: by_email(email)
#     Repo->>DB: SELECT ...
#     DB-->>Repo: row
#     Repo-->>S: User
#     S->>S: verify(password, hash)
#     S-->>R: TokenPair
#     R-->>C: 200 {access_token, token_type}
# ```
#
# ### 6.3 Where the time goes in a backend request
#
# The chart makes the case for caching and for not doing work in the request path.

# %%
import matplotlib.pyplot as plt

stages = ["Routing\n+ validation", "Auth\n(scrypt)", "DB\nquery", "Business\nlogic", "Serialise"]
ms_v1 = [1.5, 120.0, 4.0, 2.0, 1.5]
ms_cached = [1.5, 0.2, 0.8, 2.0, 1.5]

x = range(len(stages))
fig, ax = plt.subplots(figsize=(7.6, 3.8))
ax.bar([i - 0.2 for i in x], ms_v1, 0.4, label="first request", color="#a4161a")
ax.bar([i + 0.2 for i in x], ms_cached, 0.4, label="token reused / cached", color="#2a6f97")
ax.set_xticks(list(x), stages, fontsize=8)
ax.set_ylabel("milliseconds")
ax.set_title("Password hashing dominates the login path — by design")
ax.legend(fontsize=8)
ax.bar_label(ax.containers[0], fmt="%.1f", fontsize=7)
plt.tight_layout()
plt.show()

# %% [markdown]
# **Expected output:** two bars per stage; the `Auth (scrypt)` pair is ~120 ms versus
# ~0.2 ms. That 600× difference is **the feature**: deliberately slow hashing makes
# offline password cracking expensive. The engineering consequences are real:
# logins must not be in a hot loop, rate limiting is mandatory (Module 7), and you
# must never hash on a page-render path.

# %% [markdown]
# ## 7. Python Code Examples
#
# ### 7.1 Domain layer — pure, testable, no imports from frameworks

# %%
from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime, timezone
from enum import Enum
from uuid import uuid4


# ---- domain exceptions: one hierarchy, mapped once at the boundary ----------
class DomainError(Exception):
    """Base for all business-rule failures."""


class NotFound(DomainError):
    pass


class Conflict(DomainError):
    pass


class ValidationFailed(DomainError):
    def __init__(self, message: str, field_name: str | None = None) -> None:
        super().__init__(message)
        self.field_name = field_name


class PermissionDenied(DomainError):
    pass


class Unauthenticated(DomainError):
    pass


class Role(str, Enum):
    STUDENT = "student"
    FACULTY = "faculty"
    ADMIN = "admin"


@dataclass(frozen=True)
class Email:
    """Value object: a valid email cannot be constructed any other way."""

    value: str

    def __post_init__(self) -> None:
        v = self.value.strip().lower()
        # Deliberately simple: real systems should send a verification mail, which
        # is the only reliable validation.
        if "@" not in v or "." not in v.rsplit("@", 1)[-1] or len(v) > 254:
            raise ValidationFailed(f"invalid email: {self.value!r}", "email")
        object.__setattr__(self, "value", v)


@dataclass
class Student:
    student_id: str
    email: Email
    full_name: str
    programme: str
    role: Role = Role.STUDENT
    active: bool = True
    password_hash: str = field(default="", repr=False)
    created_at: datetime = field(default_factory=lambda: datetime.now(timezone.utc))

    MAX_COURSES = 6

    def __post_init__(self) -> None:
        if len(self.full_name.strip()) < 2:
            raise ValidationFailed("full_name is too short", "full_name")

    def can_enrol_another(self, current_count: int) -> bool:
        return current_count < self.MAX_COURSES

    def require_owner_or_staff(self, caller_id: str, caller_role: Role) -> None:
        """The BOLA defence, in the domain where the data lives."""
        if caller_role in (Role.ADMIN, Role.FACULTY):
            return
        if caller_id != self.student_id:
            raise PermissionDenied("you may only access your own record")


# --- domain unit tests: no HTTP, no database, no clock --------------------
s = Student("s1", Email("Hina.Raza@Example.EDU"), "Hina Raza", "BS Computer Science")
print("normalised email:", s.email.value)
print("can enrol 5th:", s.can_enrol_another(5), "| can enrol 7th:", s.can_enrol_another(6))

s.require_owner_or_staff("s1", Role.STUDENT)
print("owner access: allowed")
try:
    s.require_owner_or_staff("s2", Role.STUDENT)
except PermissionDenied as exc:
    print("other student:", exc)
s.require_owner_or_staff("faculty-1", Role.FACULTY)
print("faculty access: allowed")

# %% [markdown]
# **Expected output**
#
# ```text
# normalised email: hina.raza@example.edu
# can enrol 5th: True | can enrol 7th: False
# owner access: allowed
# other student: you may only access your own record
# faculty access: allowed
# ```
#
# Note what this layer contains: **no FastAPI, no SQLAlchemy, no `datetime.now()`
# inside logic**. `created_at` uses a default factory, and every method that needs
# "now" will take it as a parameter (see the service below). This is why the tests
# above are three lines each and run in microseconds.
#
# ### 7.2 Infrastructure — password hashing and JWT, correctly

# %%
import base64
import hashlib
import hmac
import json
import secrets
import time


class ScryptHasher:
    """Memory-hard password hashing using only the standard library.

    Storage format: scrypt$n$r$p$salt_b64$hash_b64
    """

    def __init__(self, n: int = 2 ** 14, r: int = 8, p: int = 1, dklen: int = 32) -> None:
        self.n, self.r, self.p, self.dklen = n, r, p, dklen

    def hash(self, password: str) -> str:
        salt = secrets.token_bytes(16)
        dk = hashlib.scrypt(password.encode(), salt=salt, n=self.n, r=self.r,
                            p=self.p, dklen=self.dklen, maxmem=64 * 1024 * 1024)
        b64 = lambda b: base64.b64encode(b).decode()          # noqa: E731
        return f"scrypt${self.n}${self.r}${self.p}${b64(salt)}${b64(dk)}"

    def verify(self, password: str, stored: str) -> bool:
        try:
            algo, n, r, p, salt_b64, hash_b64 = stored.split("$")
            if algo != "scrypt":
                return False
            dk = hashlib.scrypt(password.encode(), salt=base64.b64decode(salt_b64),
                                n=int(n), r=int(r), p=int(p),
                                dklen=len(base64.b64decode(hash_b64)),
                                maxmem=64 * 1024 * 1024)
        except (ValueError, TypeError):
            return False
        return hmac.compare_digest(base64.b64encode(dk).decode(), hash_b64)

    def needs_rehash(self, stored: str) -> bool:
        """Re-hash on login when cost parameters have been raised."""
        parts = stored.split("$")
        return len(parts) != 6 or int(parts[1]) < self.n


hasher = ScryptHasher(n=2 ** 14)
h1 = hasher.hash("correct horse battery staple")
h2 = hasher.hash("correct horse battery staple")
print("format prefix:", h1.split("$")[0], "| fields:", len(h1.split("$")))
print("same password, different hash (salt works):", h1 != h2)
print("verify correct:", hasher.verify("correct horse battery staple", h1))
print("verify wrong  :", hasher.verify("wrong password", h1))
print("needs rehash at same cost:", hasher.needs_rehash(h1))
print("needs rehash at higher cost:", ScryptHasher(n=2 ** 15).needs_rehash(h1))

# %% [markdown]
# **Expected output**
#
# ```text
# format prefix: scrypt | fields: 6
# same password, different hash (salt works): True
# verify correct: True
# verify wrong  : False
# needs rehash at same cost: False
# needs rehash at higher cost: True
# ```
#
# Line by line:
#
# - **`secrets.token_bytes(16)`**, not `random` — `random` is a Mersenne Twister and
#   is predictable. `secrets` uses the OS CSPRNG.
# - **Parameters travel with the hash.** Storing `n/r/p` means you can raise the cost
#   later without invalidating existing passwords; `needs_rehash` tells you when to
#   re-hash on next login.
# - **`hmac.compare_digest`** for the comparison — a plain `==` short-circuits on the
#   first differing byte and leaks timing information.
# - **No truncation of the password.** Some legacy systems silently limited to 8
#   characters; this one does not.
#
# Now the token layer:

# %%
import jwt  # PyJWT


class JwtIssuer:
    """Issues and verifies HS256 access tokens. Production: RS256 with a key pair."""

    ALGORITHM = "HS256"          # pinned — never taken from the token or config string

    def __init__(self, secret: str, issuer: str = "se-course", ttl_seconds: int = 900) -> None:
        if len(secret) < 32:
            raise ValueError("secret must be at least 32 bytes")
        self._secret, self._issuer, self._ttl = secret, issuer, ttl_seconds

    def issue(self, user_id: str, role: Role, now: int | None = None) -> str:
        now = int(time.time()) if now is None else now
        payload = {
            "sub": user_id,
            "role": role.value,
            "iss": self._issuer,
            "iat": now,
            "exp": now + self._ttl,
        }
        return jwt.encode(payload, self._secret, algorithm=self.ALGORITHM)

    def verify(self, token: str) -> dict:
        try:
            return jwt.decode(
                token, self._secret,
                algorithms=[self.ALGORITHM],     # explicit: blocks alg=none attacks
                issuer=self._issuer,
                options={"require": ["exp", "iat", "sub"]},
            )
        except jwt.ExpiredSignatureError:
            raise Unauthenticated("token expired") from None
        except jwt.InvalidTokenError as exc:
            raise Unauthenticated(f"invalid token: {exc}") from None


issuer = JwtIssuer("dev-only-secret-key-change-me-32bytes-min")
token = issuer.issue("s1", Role.STUDENT)          # issued now, TTL 900s
claims = issuer.verify(token)
print("token segments:", len(token.split(".")))
print("claims:", {k: claims[k] for k in ("sub", "role", "iss")})

# expired token: issued 2000s ago with a 900s TTL, so exp is 1100s in the past.
old = issuer.issue("s1", Role.STUDENT, now=int(time.time()) - 2000)
try:
    issuer.verify(old)
except Unauthenticated as exc:
    print("expired:", exc)

# tampered payload
header, payload, sig = token.split(".")
forged_payload = base64.urlsafe_b64encode(
    json.dumps({**json.loads(base64.urlsafe_b64decode(payload + "==")),
                "role": "admin"}).encode()).decode().rstrip("=")
try:
    issuer.verify(f"{header}.{forged_payload}.{sig}")
except Unauthenticated as exc:
    print("forged:", str(exc)[:60])

# %% [markdown]
# **Expected output**
#
# ```text
# token segments: 3
# claims: {'sub': 's1', 'role': 'student', 'iss': 'se-course'}
# expired: token expired
# forged: invalid token: Signature verification failed
#
# A note on why the token is issued with the real clock here: an earlier draft
# pinned `now` to a fixed epoch, and PyJWT correctly rejected the token with
# "The token is not yet valid (iat)" when that epoch was in the future. That is
# exactly the behaviour you want — and a reminder that time-dependent tests must
# control the clock deliberately, never incidentally.
# ```
#
# Three security properties are demonstrated, in the order they usually fail:
#
# 1. **`algorithms=[self.ALGORITHM]`** — without the list, an attacker who changes
#    `alg` to `none` (or to an asymmetric algorithm using the public key as an HMAC
#    secret) can forge tokens. This is the single most common JWT vulnerability.
# 2. **`issuer=` and `require=[...]`** — a token from another service, or one with no
#    expiry, is rejected.
# 3. **The signature covers the payload** — changing `role` to `admin` invalidates it.
#    Note that a *leaked* token still works until `exp`: that is why TTLs are short.
#
# ### 7.3 Persistence with SQLAlchemy 2.0

# %%
from sqlalchemy import ForeignKey, String, create_engine, select
from sqlalchemy.orm import DeclarativeBase, Mapped, Session, mapped_column, relationship


class Base(DeclarativeBase):
    pass


class UserRow(Base):
    __tablename__ = "users"

    id: Mapped[str] = mapped_column(String(36), primary_key=True)
    email: Mapped[str] = mapped_column(String(254), unique=True, index=True, nullable=False)
    full_name: Mapped[str] = mapped_column(String(120), nullable=False)
    programme: Mapped[str] = mapped_column(String(120), nullable=False)
    role: Mapped[str] = mapped_column(String(20), nullable=False, default="student")
    active: Mapped[bool] = mapped_column(default=True, nullable=False)
    password_hash: Mapped[str] = mapped_column(String(255), nullable=False)
    enrollments: Mapped[list["EnrollmentRow"]] = relationship(
        back_populates="student", cascade="all, delete-orphan", lazy="selectin"
    )


class CourseRow(Base):
    __tablename__ = "courses"

    code: Mapped[str] = mapped_column(String(12), primary_key=True)
    title: Mapped[str] = mapped_column(String(160), nullable=False)
    credits: Mapped[int] = mapped_column(nullable=False)
    capacity: Mapped[int] = mapped_column(default=40, nullable=False)


class EnrollmentRow(Base):
    __tablename__ = "enrollments"

    id: Mapped[str] = mapped_column(String(36), primary_key=True)
    student_id: Mapped[str] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), index=True)
    course_code: Mapped[str] = mapped_column(ForeignKey("courses.code"), index=True)
    marks: Mapped[int | None] = mapped_column(default=None)
    student: Mapped[UserRow] = relationship(back_populates="enrollments")
    course: Mapped[CourseRow] = relationship(lazy="joined")


def make_engine(url: str = "sqlite://"):
    """SQLite in-memory with a StaticPool so every session shares one database."""
    from sqlalchemy.pool import StaticPool

    kwargs = {"connect_args": {"check_same_thread": False}}
    if url.endswith("://"):
        kwargs["poolclass"] = StaticPool
    engine = create_engine(url, future=True, **kwargs)
    Base.metadata.create_all(engine)
    return engine


engine = make_engine()
with Session(engine) as session:
    session.add(CourseRow(code="CS201", title="Data Structures", credits=3, capacity=2))
    session.add(CourseRow(code="CS202", title="Databases", credits=3, capacity=40))
    session.commit()

with Session(engine) as session:
    courses = session.scalars(select(CourseRow).order_by(CourseRow.code)).all()
    print("courses:", [(c.code, c.credits, c.capacity) for c in courses])

# %% [markdown]
# **Expected output**
#
# ```text
# courses: [('CS201', 3, 2), ('CS202', 3, 40)]
# ```
#
# Decisions worth noticing:
#
# - **`Mapped[...]` + `mapped_column`** — 2.0 style. `session.query()` still works but
#   is legacy; new code should use `select()`.
# - **`lazy="selectin"` on `UserRow.enrollments`** — avoids an N+1 when listing users
#   with their enrolments: 2 queries regardless of row count.
# - **`cascade="all, delete-orphan"`** — deleting a user deletes their enrolments at
#   the ORM level; the FK also has `ondelete="CASCADE"` for DB-level integrity. Both,
#   because ORM deletes and raw SQL can bypass each other.
# - **`StaticPool` for in-memory SQLite** — without it each connection gets its own
#   empty database, which produces the confusing "table does not exist" error that
#   students hit constantly.
# - **`email` is `unique=True, index=True`** — the database, not just the service, is
#   the final authority on duplicates.
#
# ### 7.4 Repository + service: the use cases

# %%
from dataclasses import dataclass
from typing import Protocol


class UserRepository(Protocol):
    def by_email(self, email: str) -> UserRow | None: ...
    def by_id(self, user_id: str) -> UserRow | None: ...
    def add(self, user: UserRow) -> None: ...
    def list(self, limit: int, offset: int) -> list[UserRow]: ...


class SqlUserRepository:
    def __init__(self, session: Session) -> None:
        self._s = session

    def by_email(self, email: str) -> UserRow | None:
        return self._s.scalar(select(UserRow).where(UserRow.email == email))

    def by_id(self, user_id: str) -> UserRow | None:
        return self._s.get(UserRow, user_id)

    def add(self, user: UserRow) -> None:
        self._s.add(user)

    def list(self, limit: int, offset: int) -> list[UserRow]:
        return list(self._s.scalars(select(UserRow).order_by(UserRow.email)
                                    .limit(limit).offset(offset)))


@dataclass
class TokenPair:
    access_token: str
    token_type: str = "bearer"


class AuthService:
    def __init__(self, repo: UserRepository, hasher: ScryptHasher, issuer: JwtIssuer) -> None:
        self._repo, self._hasher, self._issuer = repo, hasher, issuer

    def register(self, email: str, full_name: str, programme: str, password: str,
                 role: Role = Role.STUDENT) -> UserRow:
        if len(password) < 12:
            raise ValidationFailed("password must be at least 12 characters", "password")
        address = Email(email)                       # raises ValidationFailed
        if self._repo.by_email(address.value) is not None:
            raise Conflict("an account with this email already exists")
        user = UserRow(
            id=str(uuid4()), email=address.value, full_name=full_name.strip(),
            programme=programme, role=role.value,
            password_hash=self._hasher.hash(password),
        )
        self._repo.add(user)
        return user

    def login(self, email: str, password: str) -> TokenPair:
        user = self._repo.by_email(email.strip().lower())
        # Verify even when the user is missing, to keep timing uniform.
        stored = user.password_hash if user else self._dummy_hash()
        ok = self._hasher.verify(password, stored)
        if user is None or not ok or not user.active:
            raise Unauthenticated("invalid email or password")
        return TokenPair(self._issuer.issue(user.id, Role(user.role)))

    _dummy: str | None = None

    def _dummy_hash(self) -> str:
        if AuthService._dummy is None:
            AuthService._dummy = self._hasher.hash("not-a-real-password")
        return AuthService._dummy


class StudentService:
    def __init__(self, repo: UserRepository) -> None:
        self._repo = repo

    def get(self, student_id: str) -> UserRow:
        user = self._repo.by_id(student_id)
        if user is None or user.role != Role.STUDENT.value:
            raise NotFound("student not found")
        return user


hasher_fast = ScryptHasher(n=2 ** 12)                 # faster for tests, not for prod
issuer = JwtIssuer("dev-only-secret-key-change-me-32bytes-min")
engine = make_engine()

with Session(engine) as session:
    auth = AuthService(SqlUserRepository(session), hasher_fast, issuer)
    u = auth.register("Hina@Example.edu", "Hina Raza", "BS Computer Science",
                      "a-very-long-password")
    session.commit()
    print("registered:", u.email, "| id len:", len(u.id), "| hash prefix:", u.password_hash[:6])

    try:
        auth.register("hina@example.edu", "Dup", "BS CS", "a-very-long-password")
    except Conflict as exc:
        print("duplicate:", exc)

    try:
        auth.register("bad@@example", "X Y", "BS CS", "a-very-long-password")
    except ValidationFailed as exc:
        print("validation:", exc, "| field:", exc.field_name)

    try:
        auth.register("new@example.edu", "X Y", "BS CS", "short")
    except ValidationFailed as exc:
        print("weak password:", exc)

    tokens = auth.login("HINA@example.edu", "a-very-long-password")
    print("login token type:", tokens.token_type, "| sub:",
          issuer.verify(tokens.access_token)["sub"] == u.id)

    try:
        auth.login("hina@example.edu", "wrong-password")
    except Unauthenticated as exc:
        print("bad password:", exc)

    try:
        auth.login("nobody@example.edu", "a-very-long-password")
    except Unauthenticated as exc:
        print("unknown user:", exc)

# %% [markdown]
# **Expected output**
#
# ```text
# registered: hina@example.edu | id len: 36 | hash prefix: scrypt
# duplicate: an account with this email already exists
# validation: invalid email: 'bad@@example' | field: email
# weak password: password must be at least 12 characters
# login token type: bearer | sub: True
# bad password: invalid email or password
# unknown user: invalid email or password
# ```
#
# The security details that matter:
#
# - **The same message for "wrong password" and "unknown user".** Different messages
#   let an attacker enumerate valid accounts. The *timing* is also equalised by
#   verifying against a dummy hash when the user is missing — a subtle but real
#   side channel.
# - **Email is normalised** (`Email` value object lowercases it), so
#   `HINA@example.edu` and `hina@example.edu` are one account, and the duplicate
#   check cannot be bypassed by case.
# - **`Conflict`, not `ValidationFailed`,** for a duplicate: the request was valid,
#   the state is not. That maps to 409 rather than 422.
# - **`role` is set by the server.** It is *not* taken from the request body — that
#   would be mass assignment, and would let anyone register as an admin.
#
# ### 7.5 Enrolment service — capacity, duplicates, ownership

# %%
class EnrollmentRepository(Protocol):
    def count_for_student(self, student_id: str) -> int: ...
    def count_for_course(self, course_code: str) -> int: ...
    def exists(self, student_id: str, course_code: str) -> bool: ...
    def add(self, enrollment: EnrollmentRow) -> None: ...
    def course(self, code: str) -> CourseRow | None: ...


class SqlEnrollmentRepository:
    def __init__(self, session: Session) -> None:
        self._s = session

    def count_for_student(self, student_id: str) -> int:
        return len(self._s.scalars(
            select(EnrollmentRow).where(EnrollmentRow.student_id == student_id)).all())

    def count_for_course(self, course_code: str) -> int:
        return len(self._s.scalars(
            select(EnrollmentRow).where(EnrollmentRow.course_code == course_code)).all())

    def exists(self, student_id: str, course_code: str) -> bool:
        return self._s.scalar(select(EnrollmentRow).where(
            EnrollmentRow.student_id == student_id,
            EnrollmentRow.course_code == course_code)) is not None

    def add(self, enrollment: EnrollmentRow) -> None:
        self._s.add(enrollment)

    def course(self, code: str) -> CourseRow | None:
        return self._s.get(CourseRow, code)


class EnrollmentService:
    def __init__(self, users: UserRepository, enrollments: EnrollmentRepository) -> None:
        self._users, self._enrollments = users, enrollments

    def enroll(self, caller_id: str, caller_role: Role,
               student_id: str, course_code: str) -> EnrollmentRow:
        # 1. authorisation: role AND ownership ------------------------------
        if caller_role is Role.STUDENT and caller_id != student_id:
            raise PermissionDenied("students may only enrol themselves")
        student = self._users.by_id(student_id)
        if student is None or student.role != Role.STUDENT.value:
            raise NotFound("student not found")
        # 2. domain rules --------------------------------------------------
        course = self._enrollments.course(course_code)
        if course is None:
            raise NotFound(f"course {course_code} not found")
        if self._enrollments.exists(student_id, course_code):
            raise Conflict("already enrolled in this course")
        if self._enrollments.count_for_course(course_code) >= course.capacity:
            raise Conflict(f"{course_code} is full")
        if self._enrollments.count_for_student(student_id) >= Student.MAX_COURSES:
            raise Conflict(f"enrolment limit of {Student.MAX_COURSES} reached")
        # 3. effect --------------------------------------------------------
        row = EnrollmentRow(id=str(uuid4()), student_id=student_id, course_code=course_code)
        self._enrollments.add(row)
        return row


engine = make_engine()
with Session(engine) as session:
    auth = AuthService(SqlUserRepository(session), hasher_fast, issuer)
    session.add(CourseRow(code="CS201", title="Data Structures", credits=3, capacity=2))
    session.commit()
    s1 = auth.register("s1@example.edu", "Student One", "BS CS", "a-very-long-password")
    s2 = auth.register("s2@example.edu", "Student Two", "BS CS", "a-very-long-password")
    session.commit()

    svc = EnrollmentService(SqlUserRepository(session), SqlEnrollmentRepository(session))
    e1 = svc.enroll(s1.id, Role.STUDENT, s1.id, "CS201")
    e2 = svc.enroll(s2.id, Role.STUDENT, s2.id, "CS201")
    session.commit()
    print("enrolled two:", e1.course_code, e2.course_code)

    for label, args in [
        ("duplicate", (s1.id, Role.STUDENT, s1.id, "CS201")),
        ("capacity", (s1.id, Role.ADMIN, s1.id, "CS201")),
        ("other student", (s1.id, Role.STUDENT, s2.id, "CS201")),
        ("no such course", (s1.id, Role.STUDENT, s1.id, "CS999")),
    ]:
        try:
            svc.enroll(*args)
        except DomainError as exc:
            print(f"{label}: {type(exc).__name__}: {exc}")

# %% [markdown]
# **Expected output**
#
# ```text
# enrolled two: CS201 CS201
# duplicate: Conflict: already enrolled in this course
# capacity: Conflict: CS201 is full
# other student: PermissionDenied: students may only enrol themselves
# no such course: NotFound: course CS999 not found
# ```
#
# Ordering is a design decision: **authorisation first**. Checking capacity before
# permission would leak that a course is full to someone with no right to know.
#
# **The race condition this code still has.** Two concurrent requests can both pass
# `count_for_course < capacity` and both insert, over-filling the course. The fix is
# a database constraint plus retry, not a bigger lock in Python:
#
# ```sql
# UNIQUE (student_id, course_code)          -- prevents duplicates
# ```
#
# and for capacity, either a `SELECT ... FOR UPDATE` on the course row inside the
# transaction, or a denormalised `enrolled_count` with a `CHECK (enrolled_count <=
# capacity)`. Module 12 covers the trade-off; the point here is that *application
# checks are not sufficient for invariants under concurrency*.
#
# ### 7.6 The HTTP layer: routers, dependencies, error mapping

# %%
from fastapi import APIRouter, Depends, FastAPI, Header, Request, Response, status
from fastapi.responses import JSONResponse
from pydantic import BaseModel, ConfigDict, Field


class RegisterIn(BaseModel):
    model_config = ConfigDict(extra="forbid")          # rejects unknown fields
    email: str = Field(max_length=254)
    full_name: str = Field(min_length=2, max_length=120)
    programme: str = Field(min_length=2, max_length=120)
    password: str = Field(min_length=12, max_length=128)


class LoginIn(BaseModel):
    email: str
    password: str


class TokenOut(BaseModel):
    access_token: str
    token_type: str


class StudentOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: str
    email: str
    full_name: str
    programme: str
    role: str
    active: bool


class EnrollIn(BaseModel):
    model_config = ConfigDict(extra="forbid")
    student_id: str
    course_code: str = Field(pattern=r"^[A-Z]{2}\d{3}$")


class EnrollmentOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: str
    student_id: str
    course_code: str
    marks: int | None = None


STATUS_FOR = {
    NotFound: status.HTTP_404_NOT_FOUND,
    Conflict: status.HTTP_409_CONFLICT,
    ValidationFailed: status.HTTP_422_UNPROCESSABLE_ENTITY,
    PermissionDenied: status.HTTP_403_FORBIDDEN,
    Unauthenticated: status.HTTP_401_UNAUTHORIZED,
}


def build_app(engine_) -> FastAPI:
    """Application factory: the object graph is assembled here, once."""
    app = FastAPI(title="Student Management API", version="1.0.0")

    def get_session():
        with Session(engine_) as session:
            yield session

    def caller(authorization: str | None = Header(default=None)) -> dict:
        if not authorization or not authorization.startswith("Bearer "):
            raise Unauthenticated("missing bearer token")
        claims = issuer.verify(authorization.removeprefix("Bearer ").strip())
        return {"id": claims["sub"], "role": Role(claims["role"])}

    router = APIRouter(prefix="/api/v1")

    @router.post("/auth/register", response_model=StudentOut, status_code=201)
    def register(payload: RegisterIn, session: Session = Depends(get_session)):
        svc = AuthService(SqlUserRepository(session), hasher_fast, issuer)
        user = svc.register(payload.email, payload.full_name, payload.programme, payload.password)
        session.commit()
        session.refresh(user)
        return user

    @router.post("/auth/login", response_model=TokenOut)
    def login(payload: LoginIn, session: Session = Depends(get_session)):
        svc = AuthService(SqlUserRepository(session), hasher_fast, issuer)
        tokens = svc.login(payload.email, payload.password)
        return TokenOut(access_token=tokens.access_token, token_type=tokens.token_type)

    @router.get("/students/{student_id}", response_model=StudentOut)
    def get_student(student_id: str, who: dict = Depends(caller),
                    session: Session = Depends(get_session)):
        user = StudentService(SqlUserRepository(session)).get(student_id)
        Student(user.id, Email(user.email), user.full_name, user.programme,
                Role(user.role)).require_owner_or_staff(who["id"], who["role"])
        return user

    @router.post("/enrollments", response_model=EnrollmentOut, status_code=201)
    def create_enrollment(payload: EnrollIn, response: Response, who: dict = Depends(caller),
                          session: Session = Depends(get_session)):
        svc = EnrollmentService(SqlUserRepository(session), SqlEnrollmentRepository(session))
        row = svc.enroll(who["id"], who["role"], payload.student_id, payload.course_code)
        session.commit()
        response.headers["Location"] = f"/api/v1/enrollments/{row.id}"
        return row

    app.include_router(router)

    @app.exception_handler(DomainError)
    def domain_error_handler(request: Request, exc: DomainError) -> JSONResponse:
        status_code = STATUS_FOR.get(type(exc), 500)
        body = {
            "type": f"https://api.example.edu/problems/{type(exc).__name__.lower()}",
            "title": type(exc).__name__,
            "status": status_code,
            "detail": str(exc),
            "instance": request.url.path,
        }
        headers = {"WWW-Authenticate": "Bearer"} if status_code == 401 else {}
        return JSONResponse(status_code=status_code, content=body, headers=headers)

    @app.get("/healthz", include_in_schema=False)
    def healthz() -> dict:
        return {"status": "ok"}

    return app


engine = make_engine()
app = build_app(engine)

from fastapi.testclient import TestClient
client = TestClient(app)

print("health:", client.get("/healthz").json())

r = client.post("/api/v1/auth/register", json={
    "email": "hina@example.edu", "full_name": "Hina Raza",
    "programme": "BS Computer Science", "password": "a-very-long-password"})
own_id = r.json()["id"]  # captured now: later requests reuse the name `r`
print("register:", r.status_code, "| role:", r.json()["role"], "| id is", len(own_id), "chars")

r = client.post("/api/v1/auth/register", json={
    "email": "hina@example.edu", "full_name": "Dup", "programme": "BS CS",
    "password": "a-very-long-password"})
print("duplicate register:", r.status_code, "|", r.json()["title"])

r = client.post("/api/v1/auth/register", json={
    "email": "x@example.edu", "full_name": "X Y", "programme": "BS CS",
    "password": "a-very-long-password", "role": "admin"})
print("mass-assignment attempt:", r.status_code, "| detail:", str(r.json()["detail"])[:60])

tok = client.post("/api/v1/auth/login", json={
    "email": "hina@example.edu", "password": "a-very-long-password"}).json()["access_token"]
H = {"Authorization": f"Bearer {tok}"}
me = client.post("/api/v1/auth/register", json={
    "email": "other@example.edu", "full_name": "Other Student",
    "programme": "BS CS", "password": "a-very-long-password"}).json()

print("own record:", client.get(f"/api/v1/students/{own_id}", headers=H).status_code)
print("someone else:", client.get(f"/api/v1/students/{me['id']}", headers=H).status_code)
print("no token:", client.get(f"/api/v1/students/{me['id']}").status_code)

# %% [markdown]
# **Expected output**
#
# ```text
# health: {'status': 'ok'}
# register: 201 | role: student | id is 36 chars
# duplicate register: 409 | Conflict
# mass-assignment attempt: 422 | ...
# own record: 200
# someone else: 403
# no token: 401
# ```
#
# Every line is a security property:
#
# - **`extra="forbid"`** — sending `"role": "admin"` is rejected with 422 instead of
#   being silently ignored. Silent ignoring is worse: the attacker learns nothing,
#   but neither does your own team when a real typo appears.
# - **409 for the duplicate**, because the request is valid and the state is not.
# - **403 vs 404 for another student's record.** Here we return 403 because the
#   caller already knows the id (they passed it). If the ids were guessable secrets,
#   404 would be the safer answer — an explicit, documented trade-off.
# - **401 before 403**: the dependency raises before any handler runs.
#
# **What is still missing for production:** rate limiting on `/auth/login`, refresh
# tokens, email verification, audit logging of authorisation failures, and
# `alembic` migrations. Each is named so you do not mistake a teaching app for a
# finished one.

# %% [markdown]
# ## 8. Expected Outputs
#
# | Section | Artifact | Verification |
# |---|---|---|
# | 6.3 | latency chart | auth bar ~120 ms vs ~0.2 ms cached |
# | 7.1 | domain | email normalised; 2 permission outcomes |
# | 7.2 | hashing/JWT | salted hashes; expired and forged rejected |
# | 7.3 | SQLAlchemy | two courses listed |
# | 7.4 | auth service | 7 lines incl. identical failure messages |
# | 7.5 | enrolment | 2 successes + 4 domain errors |
# | 7.6 | HTTP | 201/409/422/200/403/401 |

# %% [markdown]
# ## 9. Step-by-Step Practical Exercise
#
# **Extend the API with marks entry and a transcript.**
#
# **Step 1 — authorisation matrix.** Write the role × operation table for
# `PUT /enrollments/{id}/marks` and `GET /students/{id}/transcript`. Decide who may
# enter marks (faculty who teach the section — which needs a teaching assignment!
# a great example of a requirement pulling in a new table).
#
# **Step 2 — domain rule.** Marks 0..100, only for a graded enrolment, and no
# re-grading after results are published (use the state machine from Module 5).
#
# **Step 3 — persistence.** Add `result_status` to `EnrollmentRow` with a `CHECK`
# constraint; write an Alembic-style migration note (what would change).
#
# **Step 4 — service.** Implement `enter_marks(caller, enrollment_id, marks)` with
# authorisation → state check → range check → effect, in that order.
#
# **Step 5 — HTTP + tests.** Add the endpoint, map errors, and write tests for:
# faculty on own section (200), faculty on another section (403), student (403),
# out of range (422), already published (409), unknown enrolment (404).
#
# **Step 6 — transcript.** `GET /students/{id}/transcript` returns courses, credits,
# marks, grade and GPA, with the ownership check. Compute GPA in the **domain**, not
# in SQL — and test the boundary bands (Module 2's lesson).

# %%
AUTHZ = {
    ("PUT", "/enrollments/{id}/marks"): {"faculty": "own section only", "admin": "any", "student": "denied"},
    ("GET", "/students/{id}/transcript"): {"faculty": "any", "admin": "any", "student": "self only"},
}


def audit_authz(matrix: dict) -> list[str]:
    problems = []
    for (method, path), roles in matrix.items():
        for role in ("student", "faculty", "admin"):
            if role not in roles:
                problems.append(f"{method} {path}: role '{role}' has no documented decision")
        if method != "GET" and not any("denied" in v or "own" in v for v in roles.values()):
            problems.append(f"{method} {path}: no restrictive rule — check for BOLA")
    return problems


print("\n".join(audit_authz(AUTHZ)) or "authorisation matrix complete")

# %% [markdown]
# **Deliverables:** the matrix, `app/` with the new endpoints, `tests/` (≥12 new
# cases), a `SECURITY.md` section listing every authorisation check and where it
# lives, and a paragraph on the race condition in marks entry (two faculty saving at
# once) and how `If-Match`/versioning would solve it.

# %% [markdown]
# ## 10. Common Errors and Troubleshooting
#
# | Error | Cause | Fix |
# |---|---|---|
# | `OperationalError: no such table` | in-memory SQLite with a new connection per session | `StaticPool` + `check_same_thread=False` |
# | `DetachedInstanceError` | accessing a lazy attribute after the session closed | eager-load (`selectinload`/`joined`) or serialise inside the session |
# | Duplicate rows after `commit()` | session reused across requests | one session per request via `yield` dependency |
# | `422` with unhelpful detail | Pydantic error shape not surfaced | log `exc.errors()`; return field-level errors to the client |
# | `jwt.InvalidAlgorithmError` / `DecodeError` | algorithm not pinned or key mismatch | `algorithms=["HS256"]`, same secret/issuer |
# | Login always fails after restart | tokens signed with a random per-process key | configure a persistent secret via env var |
# | Password hash verification throws | corrupted/legacy hash format | wrap in try/except, return `False`, force reset |
# | `IntegrityError` on commit | constraint violated (unique/check) | catch and translate to a 409 domain error — do not swallow it |
# | `RuntimeError: Event loop is closed` | `TestClient(app)` reused across `asyncio` loops | create a fresh client per test, or use `httpx.ASGITransport` |
# | Secrets in logs | logging the settings object or full request body | `SecretStr`; explicit allow-list of logged fields |
#
# **Debug order for a failing backend test:** (1) does the request reach the router
# (log the path)? (2) does validation pass (422 body)? (3) does the dependency
# resolve (override present)? (4) does the service raise (domain error message)?
# (5) does the commit succeed (`IntegrityError`)? Most failures are at step 3 or 5.

# %% [markdown]
# ## 11. Best Practices
#
# **Structure**
# - Application factory (`build_app`) so tests can build an app with a test engine.
# - One session per request, one commit per use case.
# - Domain has no framework imports; infrastructure implements ports.
# - Separate `In`/`Out` models from ORM rows (excessive data exposure is a real bug).
#
# **Security**
# - `extra="forbid"` on every input model (mass assignment).
# - Server assigns roles, prices, totals and ids — never the client.
# - Password rules: KDF + per-password salt + constant-time compare + re-hash upgrade path.
# - JWT: pinned algorithm, required `exp`, short TTL, no secrets in the payload.
# - Authorisation: role **and** ownership; 401 ≠ 403.
# - Never log secrets, tokens, or whole request bodies.
#
# **Data**
# - Constraints in the database *and* checks in the service (defence in depth).
# - Migrations via Alembic in any project that will outlive a week.
# - Avoid N+1 with eager loading; measure queries in tests if it matters.
#
# **Operations**
# - `/healthz` and `/readyz`; structured logs with correlation ids; config from env.
# - Fail fast on missing configuration at start-up.

# %% [markdown]
# ## 12. Summary and Key Takeaways
#
# - Backends are **layered**, and imports point inward: transport → application →
#   domain, with infrastructure implementing inner ports.
# - **Pydantic validates shape; the service enforces domain invariants.** Merging
#   them makes business rules HTTP-only.
# - **SQLAlchemy sessions are units of work**: one per request, one commit per use
#   case, eager-load to avoid N+1, `StaticPool` for in-memory SQLite.
# - **Passwords**: `secrets` salt, memory-hard KDF, parameters stored with the hash,
#   `hmac.compare_digest`, and a re-hash path.
# - **JWT**: algorithm pinned, `exp` required, issuer checked, short TTL, no secrets
#   in the payload; revocation needs state.
# - **Authorisation needs role and ownership**; the ownership check belongs where the
#   row is. Identical failure messages prevent account enumeration.
# - **`extra="forbid"`** stops mass assignment; the server assigns roles and ids.
# - **Application-level checks do not survive concurrency** — capacity needs a
#   database constraint or a locked read.
# - **Tests at three tiers**; `app.dependency_overrides` makes API tests fast and
#   isolated.
# - A teaching app is not a production app: rate limiting, refresh tokens, email
#   verification, audit logs and migrations are named gaps, not omissions by accident.

# %% [markdown]
# ## 13. Multiple-Choice Questions
#
# *Answer key: `quizzes/SE08_quiz_answers.md`.*
#
# **Q1.** In a layered backend, which import is a violation?
# A. router → service  B. service → domain  C. domain → sqlalchemy  D. infrastructure → domain
#
# **Q2.** Pydantic validation is the right place for:
# A. "a student may hold at most 6 courses"  B. "email must match a format"
# C. "the course is full"  D. "results cannot change after publication"
#
# **Q3.** `hashlib.scrypt` requires a per-password salt because:
# A. it is faster  B. identical passwords must not produce identical hashes
# C. scrypt refuses unsalted input  D. salts are the encryption key
#
# **Q4.** Omitting `algorithms=["HS256"]` in `jwt.decode` enables:
# A. replay attacks  B. algorithm-confusion / `alg: none` forgery
# C. token expiry bypass only  D. nothing, it is optional
#
# **Q5.** Returning 403 instead of 404 for another user's record is a trade-off between:
# A. speed and correctness  B. revealing existence and confusing clients
# C. caching and security  D. REST purity and pragmatism
#
# **Q6.** `lazy="selectin"` on a relationship addresses:
# A. the N+1 query problem  B. connection pooling  C. migrations  D. deadlocks
#
# **Q7.** `extra="forbid"` in a Pydantic model prevents:
# A. SQL injection  B. mass assignment of fields like `role`
# C. duplicate emails  D. JWT forgery
#
# **Q8.** The capacity race condition in §7.5 is best fixed by:
# A. checking capacity twice  B. a database constraint or locked read inside the transaction
# C. a longer timeout  D. validating in Pydantic
#
# **Q9.** A JWT payload is:
# A. encrypted  B. base64url-encoded and signed, readable by anyone
# C. hashed  D. compressed
#
# **Q10.** The correct HTTP status for a duplicate registration is:
# A. 400  B. 409  C. 422  D. 500

# %% [markdown]
# ## 14. Short-Answer Questions
#
# 1. Explain why `domain/` must not import `fastapi`, using the phrase "test without
#    a web stack".
# 2. Why is verifying a password against a dummy hash when the user does not exist
#    worth the cost? What attack does it mitigate?
# 3. Describe the difference between Pydantic validation failure and a domain
#    conflict, including the status code and who owns the rule.
# 4. Your token TTL is 24 hours. List three consequences and one alternative design.
# 5. Explain why `create_all()` is not a migration strategy, with a concrete schema
#    change that would silently break.

# %% [markdown]
# ## 15. Scenario-Based Questions
#
# **S1.** A pen-test reports: any authenticated student can read any other student's
# transcript by changing the id. Write the fix at three layers (router, service,
# repository) and say which layer is authoritative and why.
#
# **S2.** Your API's login endpoint is being credential-stuffed at 500 req/s. Design
# the defence (rate limiting, lockout, CAPTCHA placement, monitoring) and explain why
# slowing the KDF helps against offline attacks but not online ones.
#
# **S3.** A colleague suggests storing `role` inside the JWT and trusting it for 24
# hours because "it saves a database lookup". Analyse the trade-off and propose a
# design that keeps most of the speed without the staleness risk.
#
# **S4.** You must migrate `users.email` to be case-insensitive-unique on PostgreSQL
# while the service is live. Describe the migration steps, the rollback plan, and the
# test that proves no duplicate exists afterwards.
#
# **S5.** A junior developer logs the full request body on every 422 "to help
# debugging". Explain the two distinct security problems this creates and the correct
# way to get the same debugging value.

# %% [markdown]
# ## 16. Programming Exercises
#
# **P1 (basic).** Add `GET /api/v1/students` with pagination (limit/offset, capped at
# 100) and role restriction to faculty/admin. Write 6 tests including the 403 path.
#
# **P2 (intermediate).** Implement refresh tokens: a `POST /auth/refresh` endpoint, a
# `token_version` column bumped on password change, and verification that rejects
# tokens whose version is stale. Prove revocation works with a test.
#
# **P3 (advanced).** Replace the in-memory capacity check with a PostgreSQL-safe
# implementation: add `enrolled_count` to `courses` with a `CHECK`, increment it in
# the same transaction as the insert, and write a concurrency test using two threads
# and a file-backed SQLite database that demonstrates no over-enrolment (or documents
# SQLite's locking behaviour honestly if it cannot).

# %% [markdown]
# ## 17. Assignment
#
# **Assignment SE08 — Production-Shaped Student API (100 marks)**
#
# | Part | Task | Marks |
# |---|---|---|
# | A | Layered structure with a documented dependency rule and an import-lint script that enforces it | 15 |
# | B | Domain layer with value objects and invariant tests (no framework imports) — proven by an import check | 15 |
# | C | Persistence with SQLAlchemy 2.0, constraints, eager loading, and a migration plan | 15 |
# | D | Authentication (scrypt + JWT) with the security properties demonstrated by tests | 20 |
# | E | Authorisation matrix implemented, including ownership checks and one documented 404-vs-403 decision | 15 |
# | F | Error mapping, logging with correlation ids, and `.env.example` configuration | 10 |
# | G | Test suite: ≥30 tests across the three tiers, with coverage report | 10 |
#
# **Rubric:** Part B scores zero if `domain/` imports FastAPI or SQLAlchemy. Part D
# must include a test that a forged `alg` token is rejected. Part E must include a
# test that another student's record returns 403 **and** that a missing token returns
# 401 — two different codes for two different failures.

# %% [markdown]
# ## 18. Further Reading and References
#
# **Official documentation**
# - FastAPI — <https://fastapi.tiangolo.com/> (Tutorial: dependencies, security,
#   testing; Advanced: lifespan, middleware, custom responses)
# - Pydantic v2 — <https://docs.pydantic.dev/latest/>
# - SQLAlchemy 2.0 ORM — <https://docs.sqlalchemy.org/en/20/orm/>
# - Alembic — <https://alembic.sqlalchemy.org/>
# - PyJWT — <https://pyjwt.readthedocs.io/>
# - `hashlib.scrypt` — <https://docs.python.org/3/library/hashlib.html#hashlib.scrypt>
#
# **Security references**
# - OWASP API Security Top 10 — <https://owasp.org/API-Security/>
# - OWASP ASVS (Application Security Verification Standard) — <https://owasp.org/www-project-application-security-verification-standard/>
# - OWASP Password Storage Cheat Sheet —
#   <https://cheatsheetseries.owasp.org/cheatsheets/Password_Storage_Cheat_Sheet.html>
# - RFC 8725 — JSON Web Token Best Current Practices.
#
# **Books**
# - Percival, H., Gregory, B. *Architecture Patterns with Python*, O'Reilly, 2020.
#   (Repository, unit of work, service layer — free at <https://www.cosmicpython.com/>)
# - Kleppmann, M. *Designing Data-Intensive Applications*, O'Reilly, 2017. Ch. 1–3.
#
# **Next:** `SE09_Software_Architecture.ipynb` — from one service to an architecture.
