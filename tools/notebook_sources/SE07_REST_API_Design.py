# %% [markdown]
# # SE07 — REST API Design and Web Architecture
#
# **Software Engineering and System Design · Module 7 of 13 · 9 study hours**
#
# ---
#
# An API is a **contract with clients you do not control**. Once a mobile app
# shipped against `/api/v1/students`, you cannot rename that field without breaking
# someone's release schedule. This is why API design is engineering, not preference:
# the cost of a wrong decision is paid by people you will never meet.
#
# This module covers HTTP semantics precisely (a surprising number of "REST" APIs
# violate them), the design decisions that actually matter in practice
# (resources, status codes, pagination, errors, versioning, idempotency), and
# security as a design constraint rather than an afterthought.
#
# **Honest framing.** "REST" in industry usually means *HTTP + JSON + resource
# URLs*, not Fielding's full architectural style (which forbids, among other
# things, fixed URLs and any server-side session state). We teach the pragmatic
# style and name the differences, because you will be interviewed on the pragmatic
# style and reviewed by people who know the difference.

# %% [markdown]
# ## 1. Introduction
#
# An HTTP API is a contract that outlives the team that wrote it, so this module is
# about decisions that are expensive to reverse: resource naming, method semantics,
# status codes, error shapes, pagination, versioning and caching. Each decision is
# presented with the alternative it defeats and the client behaviour it enables.
#
# You will build and exercise an API with no framework at all — the standard library
# is enough — so that when Module 8 introduces FastAPI you can see which parts are
# protocol and which parts are framework convenience.
#
# ## 2. Learning Objectives
#
# | # | Objective | Bloom's level |
# |---|---|---|
# | LO7.1 | Explain the request–response lifecycle across DNS, TCP, TLS and HTTP. | Understand |
# | LO7.2 | Apply HTTP methods, status codes and headers correctly, including idempotency and safety. | Apply |
# | LO7.3 | Design resource-oriented endpoints with correct pluralisation, nesting and actions. | Apply |
# | LO7.4 | Choose and justify pagination, filtering, sorting and versioning strategies. | Analyse |
# | LO7.5 | Design a consistent error format and validation contract. | Apply |
# | LO7.6 | Distinguish authentication from authorisation and select an appropriate scheme. | Understand / Evaluate |
# | LO7.7 | Explain rate limiting, CORS and API security risks (OWASP API Top 10). | Analyse |
# | LO7.8 | Write an OpenAPI description and use it as the contract under test. | Apply |

# %% [markdown]
# ## 3. Prerequisites
#
# - Module 6 (testing) — this module tests the API it builds.
# - Module 1 §4.13 (functional/non-functional requirements).
# - `fastapi`, `httpx`, `pydantic` from `requirements.txt`. The notebook uses
#   FastAPI's `TestClient`, which needs no server or network.

# %% [markdown]
# ## 4. Detailed Conceptual Explanations
#
# ### 4.1 Client–server and the request lifecycle
#
# A browser request to `https://api.example.edu/students/42`:
#
# 1. **DNS** resolves the host to an IP (cached at browser, OS, resolver).
# 2. **TCP** handshake (SYN, SYN-ACK, ACK) — 1 RTT.
# 3. **TLS** handshake — 1–2 RTT (TLS 1.3 can do 1; resumption 0-RTT).
# 4. **HTTP** request/response.
# 5. Connection reuse via keep-alive amortises 2–3.
#
# Consequence for design: **round trips are the unit of latency**. An API that
# requires 6 sequential calls to render one screen has already spent 6 × (RTT +
# server time). This is why response *shaping* (embedding related resources, bulk
# endpoints) exists — and why GraphQL exists.
#
# ### 4.2 HTTP methods: safe, idempotent, cacheable
#
# | Method | Safe | Idempotent | Typical use | Body |
# |---|---|---|---|---|
# | GET | yes | yes | read | no (discouraged) |
# | HEAD | yes | yes | metadata | no |
# | POST | no | **no** | create, non-idempotent actions | yes |
# | PUT | no | **yes** | full replace | yes |
# | PATCH | no | **not guaranteed** | partial update | yes |
# | DELETE | no | yes | remove | no |
# | OPTIONS | yes | yes | capabilities / CORS preflight | no |
#
# - **Safe** = no intended state change. Crawlers and prefetchers may call safe
#   methods freely — so a `GET /students/42/delete` is a **security defect**.
# - **Idempotent** = N identical requests have the same effect as one. This is what
#   makes automatic retries safe. `POST` is not idempotent, which is why payment
#   APIs require an idempotency key (Section 4.14).
#
# ### 4.3 Status codes that matter
#
# | Code | Meaning | When to use it (and when not) |
# |---|---|---|
# | 200 | OK | successful GET/PUT/PATCH with a body |
# | 201 | Created | successful POST that created a resource — include `Location` |
# | 202 | Accepted | queued for async processing |
# | 204 | No Content | success with nothing to return (DELETE) |
# | 301/308 | Moved | permanent; 308 preserves the method |
# | 304 | Not Modified | conditional GET (`If-None-Match`) |
# | 400 | Bad Request | malformed syntax (not validation of a well-formed body) |
# | 401 | Unauthorized | **not authenticated** (missing/invalid credentials) |
# | 403 | Forbidden | authenticated but not allowed |
# | 404 | Not Found | resource absent **or hidden for security** |
# | 405 | Method Not Allowed | path exists, method does not (send `Allow`) |
# | 409 | Conflict | state conflict — duplicate, version mismatch, capacity |
# | 410 | Gone | permanently removed |
# | 412 | Precondition Failed | `If-Match` version check |
# | 422 | Unprocessable Content | syntactically valid, semantically invalid |
# | 429 | Too Many Requests | rate limited (send `Retry-After`) |
# | 500 | Internal Server Error | your bug |
# | 503 | Service Unavailable | dependency down / maintenance |
# | 504 | Gateway Timeout | upstream timeout |
#
# **The three most common mistakes:** returning 200 with `{"error": ...}` (breaks
# every client's error handling), using 401 when you mean 403, and using 400 for
# validation failures that should be 422 (or 409 for conflicts).
#
# ### 4.4 Headers worth knowing
#
# | Header | Direction | Purpose |
# |---|---|---|
# | `Content-Type` | both | media type of the body (`application/json`) |
# | `Accept` | request | media types the client can handle |
# | `Authorization` | request | `Bearer <token>` |
# | `Location` | response | URI of the created resource |
# | `ETag` / `If-None-Match` | both | caching + optimistic concurrency |
# | `If-Match` | request | conditional update ("only if version 7") |
# | `Cache-Control` | both | `no-store`, `max-age=60`, `private` |
# | `Retry-After` | response | with 429/503 |
# | `X-RateLimit-*` | response | quota information (convention, not standard) |
# | `Link` | response | pagination links (`rel="next"`) |
#
# ### 4.5 REST constraints (Fielding, 2000)
#
# 1. **Client–server** separation.
# 2. **Statelessness** — each request carries all context; no server session.
# 3. **Cacheability** — responses declare their freshness.
# 4. **Uniform interface** — resources identified by URI, manipulated through
#    representations, self-descriptive messages, HATEOAS.
# 5. **Layered system** — intermediaries (proxies, gateways) are invisible.
# 6. **Code on demand** (optional).
#
# **Statelessness is the one that matters most operationally**: it is what lets you
# run 10 identical instances behind a load balancer, restart any of them, and
# scale horizontally. Sessions in server memory break this — use a signed token or a
# shared store.
#
# ### 4.6 Resource naming
#
# | Do | Don't | Why |
# |---|---|---|
# | `/students` | `/getStudents` | nouns; HTTP already has verbs |
# | `/students/42/enrollments` | `/enrollments?studentId=42` (for a sub-collection that belongs to the student) | hierarchy where ownership is real |
# | `/courses/cs201/sections` | `/courseSections?course=cs201` | readable nesting |
# | `/students/42/transcript` | `/getStudentTranscript?id=42` | a derived resource, singular |
# | lowercase-with-hyphens | `camelCase` or `snake_case` in paths | case-insensitivity of hosts, consistency |
# | plural collections | `/student` | consistency; every collection is a set |
#
# **Nesting depth ≤ 2.** `/a/1/b/2/c/3` is a sign you need a top-level resource or a
# query parameter. Actions that are not CRUD (`POST /enrollments/42/approve`) are
# acceptable — the "REST purity" objection is less important than clarity.
#
# ### 4.7 Pagination
#
# | Strategy | Request | Pros | Cons |
# |---|---|---|---|
# | Offset/limit | `?offset=40&limit=20` | simple, jumpable | slow on big offsets; items shift on insert |
# | Page number | `?page=3&per_page=20` | familiar to humans | same shift problem |
# | Cursor/keyset | `?cursor=eyJpZCI6NDB9&limit=20` | stable, fast at any depth | no random access |
#
# Default to **cursor** for large or fast-changing collections, offset for small
# admin tables. Always return a machine-readable `next` and the page size actually
# applied; cap `limit` server-side (e.g. 100) or a client will request 1,000,000.
#
# ### 4.8 Versioning
#
# | Strategy | Example | Trade-off |
# |---|---|---|
# | URI path | `/api/v1/students` | explicit, cache-friendly, easy to route; "ugly" |
# | Query param | `/students?version=1` | simple; pollutes caching |
# | Header | `Accept: application/vnd.edu.v1+json` | purist; harder to test/debug |
# | No versioning (tolerant) | add fields only | works until you must break |
#
# **Practical recommendation:** URI major version + additive-only evolution within a
# version. Removing a field, changing a type, or changing semantics is a **breaking
# change** and needs a new major version with a deprecation window (`Deprecation`
# and `Sunset` headers).
#
# ### 4.9 Error format (RFC 9457, Problem Details)
#
# ```json
# {
#   "type": "https://api.example.edu/problems/prerequisite-missing",
#   "title": "Prerequisite not satisfied",
#   "status": 422,
#   "detail": "CS301 requires CS201",
#   "instance": "/api/v1/enrollments"
# }
# ```
#
# A single, documented error shape is worth more than perfect status codes: clients
# can write one handler. Include a **stable machine code** (`type` or `code`) —
# never make clients parse English.
#
# ### 4.10 Validation
#
# Validate at the **boundary** and fail fast with field-level detail:
#
# ```json
# {"status": 422, "errors": [{"field": "marks", "code": "range", "message": "must be 0..100"}]}
# ```
#
# Rules: validate types and formats (Pydantic), then **domain invariants** in the
# service layer (duplicate enrolment, capacity) — those are 409s, not 422s. Never
# trust client-supplied ids for ownership (Module 8 security).
#
# ### 4.11 Authentication vs authorisation
#
# - **Authentication** — *who are you?* (login, token validation).
# - **Authorisation** — *what may you do?* (roles, scopes, ownership checks).
#
# They are different failures: 401 vs 403. A token proves identity; it does not
# grant permission. **Every** endpoint needs an explicit authorisation decision —
# the most common API vulnerability (BOLA, OWASP API #1) is an endpoint that
# authenticates the caller but never checks that the requested object belongs to
# them.
#
# Schemes: API keys (machine-to-machine, coarse), OAuth 2.0 + OIDC (delegated
# user auth), JWT bearer tokens (stateless, must be short-lived and revocable via a
# deny-list or short TTL), mTLS (service-to-service).
#
# ### 4.12 Rate limiting
#
# Algorithms: fixed window (bursty at boundaries), sliding window, **token bucket**
# (allows bursts up to bucket size, refills at a steady rate), leaky bucket.
#
# Return `429` + `Retry-After` + quota headers. Limit per **identity**, not per IP
# (NAT shares IPs); separate read from write budgets; make limits visible in docs.
#
# ### 4.13 CORS, in one paragraph
#
# Browsers enforce the same-origin policy. For cross-origin XHR/fetch, the browser
# sends a **preflight** `OPTIONS` and checks `Access-Control-Allow-Origin` /
# `-Methods` / `-Headers`. CORS is a **browser** protection, not a server security
# control: a non-browser client ignores it entirely. Never use CORS as
# authorisation, and never reflect any origin with credentials enabled.
#
# ### 4.14 Idempotency
#
# For non-idempotent operations (payments, enrolment), accept an
# `Idempotency-Key` header. The server stores the key with the response; a repeat
# with the same key returns the stored response instead of repeating the effect.
# This is the difference between "the retry charged twice" and "the retry was safe".
#
# ### 4.15 OpenAPI as the contract
#
# An OpenAPI document is the machine-readable form of the contract. It enables:
# generated clients, contract tests, documentation, and linting. **Design-first**
# (write the spec, then implement) is better for teams; **code-first** (FastAPI
# generates it) is faster for solo work. Either way, **the spec must be in version
# control and tested**, or it is fiction.

# %% [markdown]
# ## 5. Real-World Examples
#
# - **Stripe** — the reference for idempotency keys, versioned APIs and excellent
#   error objects. Their API docs are a design document worth studying.
# - **GitHub** — cursor pagination via `Link` headers, `X-RateLimit-*` headers, ETags.
# - **Google APIs** — `google.rpc.Status` error model, resource-oriented naming, AIP
#   design guides (public and opinionated).
# - **Twilio** — pragmatic use of `POST` for actions and explicit status callbacks.
# - **University portals** — the classic BOLA bug: `/students/42/grades` returns any
#   student's grades if the caller is authenticated but ownership is unchecked.

# %% [markdown]
# ## 6. Diagrams and Visualizations
#
# ### 6.1 Request lifecycle with caching and rate limiting
#
# ```mermaid
# sequenceDiagram
#     participant C as Client
#     participant CDN as CDN / Proxy
#     participant GW as API Gateway
#     participant S as Service
#     participant DB as Database
#     C->>CDN: GET /api/v1/courses?cursor=abc
#     alt cache hit (fresh)
#         CDN-->>C: 200 (X-Cache: HIT)
#     else cache miss
#         CDN->>GW: forward
#         GW->>GW: authenticate + rate limit
#         alt quota exceeded
#             GW-->>C: 429 + Retry-After
#         else allowed
#             GW->>S: GET /courses
#             S->>DB: SELECT ... LIMIT 21
#             DB-->>S: rows
#             S-->>CDN: 200 + Cache-Control
#             CDN-->>C: 200 (X-Cache: MISS)
#         end
#     end
# ```
#
# ### 6.2 Where latency goes
#
# The chart below is a realistic budget for one API call. It exists to make the
# point that **your code is usually not the bottleneck** — and that a design that
# adds calls adds latency multiplicatively.

# %%
import matplotlib.pyplot as plt

components = ["DNS (cached)", "TCP+TLS", "Gateway\nauth", "App logic", "DB query", "Serialise"]
ms = [1, 45, 3, 8, 12, 4]

fig, ax = plt.subplots(figsize=(7.5, 3.6))
bars = ax.barh(components, ms, color=["#8ecae6", "#a4161a", "#219ebc", "#023047", "#fb8500", "#8ecae6"])
ax.set_xlabel("milliseconds")
ax.set_title(f"One request ≈ {sum(ms)} ms; the TLS handshake dominates a cold call")
ax.bar_label(bars, fmt="%d ms", padding=2, fontsize=8)
ax.set_xlim(0, max(ms) * 1.25)
plt.tight_layout()
plt.show()

# %% [markdown]
# **Expected output:** a horizontal bar chart where the `TCP+TLS` bar (45 ms) is
# more than three times any other. Two conclusions follow directly: (1) **connection
# reuse matters**, which is why HTTP/2 and keep-alive are not optional; (2) an
# endpoint that fans out to 5 backend services sequentially spends 5× the app
# logic. Both are architectural, not micro-optimisations.

# %% [markdown]
# ## 7. Python Code Examples
#
# ### 7.1 A resource model and a hand-rolled HTTP-sensible service
#
# Before FastAPI does the work for us, it is worth seeing the design decisions in
# plain Python so that the framework's magic is not mistaken for the design.

# %%
from dataclasses import dataclass, field, asdict
from datetime import datetime, timezone
from enum import Enum
from typing import Any
from uuid import uuid4


class Status(str, Enum):
    ACTIVE = "active"
    SUSPENDED = "suspended"


@dataclass
class Student:
    student_id: str
    roll_no: str
    name: str
    programme: str
    status: Status = Status.ACTIVE
    created_at: str = field(default_factory=lambda: datetime.now(timezone.utc).isoformat())

    def to_json(self) -> dict[str, Any]:
        return asdict(self)


class ApiError(Exception):
    """One error type carrying everything the HTTP layer needs."""

    def __init__(self, status: int, code: str, detail: str,
                 field: str | None = None, headers: dict[str, str] | None = None) -> None:
        super().__init__(detail)
        self.status, self.code, self.detail = status, code, detail
        self.field, self.headers = field, headers or {}

    def problem(self) -> dict[str, Any]:
        body: dict[str, Any] = {
            "type": f"https://api.example.edu/problems/{self.code}",
            "title": self.code.replace("-", " ").title(),
            "status": self.status,
            "detail": self.detail,
        }
        if self.field:
            body["errors"] = [{"field": self.field, "code": self.code, "message": self.detail}]
        return body


SAMPLE = [
    Student("s1", "2024-CS-017", "Hina Raza", "BS Computer Science"),
    Student("s2", "2024-CS-018", "Bilal Ahmed", "BS Computer Science"),
    Student("s3", "2024-DS-004", "Ayesha Khan", "BS Data Science"),
]

# --- cursor pagination: opaque, stable, keyset-based ----------------------
import base64, json


def encode_cursor(index: int) -> str:
    return base64.urlsafe_b64encode(json.dumps({"i": index}).encode()).decode().rstrip("=")


def decode_cursor(cursor: str) -> int:
    padded = cursor + "=" * (-len(cursor) % 4)
    return int(json.loads(base64.urlsafe_b64decode(padded))["i"])


def list_students(rows: list[Student], cursor: str | None = None,
                  limit: int = 2, programme: str | None = None) -> dict[str, Any]:
    if limit < 1 or limit > 100:
        raise ApiError(422, "invalid-limit", "limit must be between 1 and 100", field="limit")
    start = decode_cursor(cursor) if cursor else 0
    filtered = [r for r in rows if programme is None or r.programme == programme]
    page = filtered[start:start + limit]
    nxt = start + limit
    body = {
        "items": [r.to_json() for r in page],
        "page_size": len(page),
    }
    if nxt < len(filtered):
        body["next"] = encode_cursor(nxt)
    return body


print(list_students(SAMPLE, limit=2)["items"][1]["name"])
page2 = list_students(SAMPLE, cursor=encode_cursor(2), limit=2)
print("page2 names:", [s["name"] for s in page2["items"]], "| has next:", "next" in page2)

try:
    list_students(SAMPLE, limit=500)
except ApiError as exc:
    print("rejected:", exc.status, exc.problem()["detail"])

# %% [markdown]
# **Expected output**
#
# ```text
# Bilal Ahmed
# page2 names: ['Ayesha Khan'] | has next: False
# rejected: 422 limit must be between 1 and 100
# ```
#
# Design decisions visible in 40 lines:
#
# - **Cursor, not offset.** `encode_cursor` hides the internal index; the client
#   must not construct one. Changing the internal representation later is not a
#   breaking change.
# - **`page_size` is what was applied**, not what was requested. Clients that assume
#   `limit` was honoured produce subtle bugs.
# - **`next` is absent** on the last page rather than `null` — one less state for
#   clients to mishandle.
# - **Errors carry a stable `code`** (`invalid-limit`) so clients can branch without
#   string matching.
# - **The limit cap is server-side.** A client asking for 500 gets a 422, not a
#   3-second query.
#
# ### 7.2 The same API in FastAPI, with tests
#
# FastAPI gives us validation, OpenAPI generation and dependency injection. The
# design decisions from §7.1 are preserved — that is the point.

# %%
from fastapi import FastAPI, HTTPException, Query, Response, status
from fastapi.testclient import TestClient
from pydantic import BaseModel, Field


class StudentIn(BaseModel):
    roll_no: str = Field(min_length=4, max_length=20, pattern=r"^\d{4}-[A-Z]{2}-\d{3}$")
    name: str = Field(min_length=2, max_length=80)
    programme: str = Field(min_length=2, max_length=80)


class StudentOut(BaseModel):
    student_id: str
    roll_no: str
    name: str
    programme: str
    status: Status


app = FastAPI(title="Student Management API", version="1.0.0")
DB: dict[str, Student] = {s.student_id: s for s in SAMPLE}


@app.get("/api/v1/students", response_model=dict)
def list_students_endpoint(
    limit: int = Query(20, ge=1, le=100),
    cursor: str | None = Query(None),
    programme: str | None = Query(None),
) -> dict:
    rows = list(DB.values())
    return list_students(rows, cursor=cursor, limit=limit, programme=programme)


@app.get("/api/v1/students/{student_id}", response_model=StudentOut)
def get_student(student_id: str) -> Student:
    student = DB.get(student_id)
    if student is None:
        raise HTTPException(status_code=404, detail="student not found")
    return student


@app.post("/api/v1/students", response_model=StudentOut, status_code=status.HTTP_201_CREATED)
def create_student(payload: StudentIn, response: Response) -> Student:
    if any(s.roll_no == payload.roll_no for s in DB.values()):
        raise HTTPException(status_code=409, detail="roll_no already exists")
    student = Student(str(uuid4()), payload.roll_no, payload.name, payload.programme)
    DB[student.student_id] = student
    response.headers["Location"] = f"/api/v1/students/{student.student_id}"
    return student


@app.delete("/api/v1/students/{student_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_student(student_id: str) -> Response:
    if DB.pop(student_id, None) is None:
        raise HTTPException(status_code=404, detail="student not found")
    return Response(status_code=204)


client = TestClient(app)

r = client.get("/api/v1/students", params={"limit": 2})
print("GET list:", r.status_code, [s["name"] for s in r.json()["items"]], "next:", "next" in r.json())

r = client.post("/api/v1/students", json={
    "roll_no": "2025-CS-001", "name": "Sara Malik", "programme": "BS Computer Science"})
print("POST create:", r.status_code, "Location:", r.headers.get("location") is not None)
print("POST duplicate:", client.post("/api/v1/students", json={
    "roll_no": "2025-CS-001", "name": "X Y", "programme": "BS Computer Science"}).status_code)
print("POST invalid roll:", client.post("/api/v1/students", json={
    "roll_no": "nope", "name": "A B", "programme": "BS CS"}).status_code)
print("GET missing:", client.get("/api/v1/students/does-not-exist").status_code)
print("DELETE twice:", client.delete("/api/v1/students/s3").status_code,
      client.delete("/api/v1/students/s3").status_code)

# %% [markdown]
# **Expected output**
#
# ```text
# GET list: 200 ['Hina Raza', 'Bilal Ahmed'] next: True
# POST create: 201 Location: True
# POST duplicate: 409
# POST invalid roll: 422
# GET missing: 404
# DELETE twice: 204 404
# ```
#
# Every number is a **design decision**:
#
# | Response | Why it is correct |
# |---|---|
# | `201` + `Location` | the resource now exists at a known URI |
# | `409` on duplicate | the request was valid; the *state* conflicts |
# | `422` on `"nope"` | syntactically fine JSON, semantically invalid field |
# | `404` on missing | never leak whether an id existed |
# | `204` then `404` | DELETE is idempotent **in effect**, not in response; both are acceptable, and the second call proves no double-delete |
#
# **A subtlety worth stating:** `DELETE` returning 404 the second time does not
# violate idempotency — the *server state* is the same after both calls. Some teams
# return 204 always; both are defensible, but document which you chose.
#
# ### 7.3 Testing the contract, not the implementation
#
# Module 6's discipline applies: assert status codes and *payload shape*, and derive
# cases from the specification table in §4.3.

# %%
checks = [
    ("create then read", lambda: client.get(
        f"/api/v1/students/{[s for s in DB.values() if s.roll_no == '2025-CS-001'][0].student_id}"
    ).status_code == 200),
    ("unknown method on collection", lambda: client.put("/api/v1/students", json={}).status_code in (405, 422)),
    ("limit above cap", lambda: client.get("/api/v1/students", params={"limit": 101}).status_code == 422),
    ("limit zero", lambda: client.get("/api/v1/students", params={"limit": 0}).status_code == 422),
    ("filter by programme", lambda: all(
        s["programme"] == "BS Data Science"
        for s in client.get("/api/v1/students", params={"programme": "BS Data Science"}).json()["items"])),
    ("openapi documents paths", lambda: "/api/v1/students" in client.get("/openapi.json").json()["paths"]),
]

for name, fn in checks:
    try:
        ok = bool(fn())
    except Exception as exc:                        # noqa: BLE001
        ok, name = False, f"{name} (raised {type(exc).__name__}: {exc})"
    print(f"{'PASS' if ok else 'FAIL'}  {name}")

spec = client.get("/openapi.json").json()
print("\npaths:", len(spec["paths"]), "| schemas:", sorted(spec["components"]["schemas"]))

# %% [markdown]
# **Expected output**
#
# ```text
# PASS  create then read
# PASS  unknown method on collection
# PASS  limit above cap
# PASS  limit zero
# PASS  filter by programme
# PASS  openapi documents paths
#
# paths: 3 | schemas: ['HTTPValidationError', 'StudentIn', 'StudentOut', 'ValidationError']
# ```
#
# The last line is the **contract check**: three paths and four schemas, generated
# from the code. If a colleague deletes an endpoint, `len(spec["paths"])` changes
# and a contract test catches it before a client does.
#
# ### 7.4 Authentication and authorisation, demonstrated
#
# Two layers, deliberately separate: a dependency that resolves the *caller*, and a
# check that decides *access*. The BOLA vulnerability is the absence of the second.

# %%
from fastapi import Depends, Header


class Caller(BaseModel):
    user_id: str
    role: str
    scopes: list[str] = []


TOKENS = {                      # a REAL system verifies a signed JWT; see Module 8
    "tok-admin": Caller(user_id="u-admin", role="admin", scopes=["students:read", "students:write"]),
    "tok-student-17": Caller(user_id="s1", role="student", scopes=["students:read"]),
}


def current_caller(authorization: str | None = Header(default=None)) -> Caller:
    """Authentication: identify the caller, or 401."""
    if not authorization or not authorization.startswith("Bearer "):
        raise HTTPException(status_code=401, detail="missing bearer token",
                            headers={"WWW-Authenticate": "Bearer"})
    token = authorization.removeprefix("Bearer ").strip()
    caller = TOKENS.get(token)
    if caller is None:
        raise HTTPException(status_code=401, detail="invalid token")
    return caller


def require_scope(scope: str):
    """Authorisation factory: 403 when the caller lacks the scope."""
    def dependency(caller: Caller = Depends(current_caller)) -> Caller:
        if scope not in caller.scopes:
            raise HTTPException(status_code=403, detail=f"missing scope {scope}")
        return caller
    return dependency


@app.get("/api/v1/me")
def me(caller: Caller = Depends(current_caller)) -> dict:
    return {"user_id": caller.user_id, "role": caller.role}


@app.delete("/api/v1/admin/students/{student_id}", status_code=204)
def admin_delete(student_id: str, caller: Caller = Depends(require_scope("students:write"))) -> Response:
    if DB.pop(student_id, None) is None:
        raise HTTPException(status_code=404, detail="student not found")
    return Response(status_code=204)


print("no token      :", client.get("/api/v1/me").status_code)
print("bad token     :", client.get("/api/v1/me", headers={"Authorization": "Bearer nope"}).status_code)
print("student token :", client.get("/api/v1/me", headers={"Authorization": "Bearer tok-student-17"}).json())
print("student delete:", client.delete("/api/v1/admin/students/s2",
                                       headers={"Authorization": "Bearer tok-student-17"}).status_code)
print("admin delete  :", client.delete("/api/v1/admin/students/s2",
                                       headers={"Authorization": "Bearer tok-admin"}).status_code)

# %% [markdown]
# **Expected output**
#
# ```text
# no token      : 401
# bad token     : 401
# student token : {'user_id': 's1', 'role': 'student'}
# student delete: 403
# admin delete  : 204
# ```
#
# **401 is not 403.** The student token is valid (authenticated) but lacks
# `students:write` (not authorised). Merging these into one code makes debugging
# auth problems impossible and leaks less information than you think.
#
# The remaining BOLA risk: a `/students/{id}/grades` endpoint must check
# `caller.user_id == student_id or caller.role in {"faculty", "admin"}`. **Scope
# alone is not ownership.** That check belongs in the service layer where the data
# is, not in a decorator that cannot see the row.
#
# ### 7.5 Idempotency keys
#
# One small piece of state turns an unsafe `POST` into something safe to retry.

# %%
IDEMPOTENCY: dict[tuple[str, str], dict] = {}       # (caller, key) -> stored response


@app.post("/api/v1/enrollments", status_code=201)
def create_enrollment(
    body: dict,
    idempotency_key: str | None = Header(default=None, alias="Idempotency-Key"),
    caller: Caller = Depends(current_caller),
) -> dict:
    if idempotency_key:
        stored = IDEMPOTENCY.get((caller.user_id, idempotency_key))
        if stored is not None:
            return {**stored, "_replayed": True}
    created = {"enrollment_id": str(uuid4())[:8], "course": body.get("course", "?")}
    if idempotency_key:
        IDEMPOTENCY[(caller.user_id, idempotency_key)] = created
    return created


h = {"Authorization": "Bearer tok-student-17", "Idempotency-Key": "enrol-req-1"}
first = client.post("/api/v1/enrollments", json={"course": "CS201"}, headers=h).json()
second = client.post("/api/v1/enrollments", json={"course": "CS201"}, headers=h).json()
print("first :", first)
print("second:", second)
print("same enrollment id:", first["enrollment_id"] == second["enrollment_id"])

h2 = {"Authorization": "Bearer tok-student-17", "Idempotency-Key": "enrol-req-2"}
third = client.post("/api/v1/enrollments", json={"course": "CS201"}, headers=h2).json()
print("different key, new id:", third["enrollment_id"] != first["enrollment_id"])

# %% [markdown]
# **Expected output**
#
# ```text
# first : {'enrollment_id': '<8 hex>', 'course': 'CS201'}
# second: {'enrollment_id': '<8 hex>', 'course': 'CS201', '_replayed': True}
# same enrollment id: True
# different key, new id: True
# ```
#
# The second call created nothing — it **replayed** the first response. The
# `_replayed` marker is a teaching aid; production systems return the identical
# body and status so the client cannot tell (and does not need to).
#
# What this implementation omits, and you must know for production: keys must be
# **scoped to the caller** (done), **stored with a TTL** (not done), **persisted**
# (in-memory dies on restart), and **written in the same transaction** as the
# effect (not done — this is the hard part, and the outbox pattern in Module 10
# addresses it). A naive in-memory key store is worse than none, because it gives
# false confidence across deploys.
#
# ### 7.6 Rate limiting with a token bucket

# %%
import time


class TokenBucket:
    def __init__(self, capacity: int, refill_per_sec: float, clock=time.monotonic) -> None:
        self.capacity = capacity
        self.tokens = float(capacity)
        self.refill = refill_per_sec
        self._clock = clock
        self._last = clock()

    def allow(self, cost: int = 1) -> bool:
        now = self._clock()
        self.tokens = min(self.capacity, self.tokens + (now - self._last) * self.refill)
        self._last = now
        if self.tokens >= cost:
            self.tokens -= cost
            return True
        return False


class FakeClock:
    def __init__(self) -> None:
        self.t = 0.0

    def __call__(self) -> float:
        return self.t

    def advance(self, dt: float) -> None:
        self.t += dt


clock = FakeClock()
bucket = TokenBucket(capacity=3, refill_per_sec=1, clock=clock)
results = [bucket.allow() for _ in range(4)]
print("first four calls:", results)
clock.advance(2)                                   # 2 seconds -> 2 tokens back
print("after 2s:", [bucket.allow() for _ in range(3)])

# %% [markdown]
# **Expected output**
#
# ```text
# first four calls: [True, True, True, False]
# after 2s: [True, True, False]
# ```
#
# The bucket allows a **burst** of 3 (the capacity) then settles to the refill
# rate, which is the behaviour clients actually want. A fixed window would have
# allowed 3 in the last millisecond of one window and 3 in the first of the next —
# a 6-request burst that defeats the limit.
#
# In production the bucket must be **shared** across instances (Redis), which makes
# it a distributed-systems problem: the check-and-decrement must be atomic
# (Module 11).

# %% [markdown]
# ## 8. Expected Outputs
#
# | Section | Artifact | Verification |
# |---|---|---|
# | 6.2 | latency budget | TLS bar ≈ 3× the next largest |
# | 7.1 | cursor pagination | 2 items, then 1 with no `next`; 422 on limit 500 |
# | 7.2 | FastAPI CRUD | 201/409/422/404/204→404 |
# | 7.3 | contract checks | 6 PASS; 3 paths, 4 schemas |
# | 7.4 | authn/authz | 401, 401, 200, 403, 204 |
# | 7.5 | idempotency | replay flag, same id |
# | 7.6 | token bucket | `[T,T,T,F]` then `[T,T,F]` |

# %% [markdown]
# ## 9. Step-by-Step Practical Exercise
#
# **Design and implement `/api/v1/courses` and `/api/v1/enrollments`.**
#
# **Step 1 — write the specification first** (a table, not code):
#
# | Method | Path | Success | Errors | Notes |
# |---|---|---|---|---|
# | GET | `/courses` | 200 | 422 | cursor pagination, `?department=` filter |
# | GET | `/courses/{code}` | 200 | 404 | |
# | POST | `/courses` | 201 | 409, 422 | admin only |
# | PATCH | `/courses/{code}` | 200 | 404, 409, 422 | partial; `If-Match` optional |
# | DELETE | `/courses/{code}` | 204 | 404, 409 | 409 if sections exist |
# | POST | `/enrollments` | 201 | 401, 403, 409, 422 | idempotency key |
# | DELETE | `/enrollments/{id}` | 204 | 401, 403, 404 | student owns it |
#
# **Step 2 — decide the error codes** for: course full, prerequisite missing,
# already enrolled, credit limit exceeded. (Answer: 409, 422, 409, 409 — and defend
# each; a defensible alternative for "course full" is 409 with `Retry-After`.)
#
# **Step 3 — implement** with FastAPI, Pydantic models, a dependency for the caller,
# and an ownership check for the enrolment DELETE.
#
# **Step 4 — write ≥15 `TestClient` tests**, one per row of the table plus each
# error code.
#
# **Step 5 — export `openapi.json`** and commit it; add a test asserting the paths
# and that no endpoint lacks a `401` response.
#
# **Step 6 — lint the spec**: does every endpoint document its error responses?

# %%
COURSE_SPEC = {
    ("GET", "/courses"): (200, [422]),
    ("POST", "/enrollments"): (201, [401, 403, 409, 422]),
}


def check_spec(table: dict) -> list[str]:
    problems = []
    for (method, path), (ok, errors) in table.items():
        if not path.startswith("/api/v1"):
            problems.append(f"{method} {path}: missing /api/v1 prefix")
        if ok not in range(200, 300):
            problems.append(f"{method} {path}: success code {ok} is not 2xx")
        if method in {"POST", "PATCH"} and 422 not in errors:
            problems.append(f"{method} {path}: write endpoint documents no 422")
        if method not in {"GET", "HEAD", "OPTIONS"} and 401 not in errors:
            problems.append(f"{method} {path}: unauthenticated write path not documented")
    return problems


print("\n".join(check_spec(COURSE_SPEC)) or "spec looks consistent")
print("\nNow extend COURSE_SPEC to all seven rows and re-run.")

# %% [markdown]
# **Deliverables:** `spec.md` (the table), `app/` implementation, `tests/` with ≥15
# cases, `openapi.json`, and a `DESIGN_NOTES.md` answering: why cursor over offset;
# why 409 rather than 422 for capacity; where the ownership check lives and why that
# layer.

# %% [markdown]
# ## 10. Common Errors and Troubleshooting
#
# | Problem | Cause | Fix |
# |---|---|---|
# | CORS error in the browser but `curl` works | missing `OPTIONS` handling / allowed origin | configure `CORSMiddleware` with explicit origins; never `allow_origins=["*"]` with credentials |
# | `422` on a valid-looking body | Pydantic v2 strictness (e.g. `"5"` for an `int`, wrong enum case) | read `detail[].loc`/`msg`; coerce on the client or relax the type deliberately |
# | Trailing-slash redirect breaks POST | FastAPI/Starlette redirects `/x` → `/x/` with 307, losing some clients | define paths consistently; `redirect_slashes=False` if needed |
# | `405` unexpectedly | route exists but method differs | check `Allow` header; check router prefixes |
# | Token works in `/docs` but not in tests | missing `Authorization` header in `TestClient` calls | pass headers explicitly; factor a fixture |
# | Pagination returns duplicates | offset pagination + concurrent inserts | switch to cursor/keyset |
# | `Location` header missing | returned a dict with 201 | set `response.headers["Location"]` or use `Response` |
# | API returns 200 with an error body | error handling swallowed the exception | raise `HTTPException`; add a global exception handler that maps domain errors |
# | Rate limit not applied under load | in-process bucket per worker | shared store (Redis) with atomic decrement |
# | Secrets in `openapi.json` or examples | credentials in docstrings/defaults | use `Field(examples=...)` with fake data; scan in CI |
#
# **Debugging API problems, in order:** status code → headers (`Content-Type`,
# `WWW-Authenticate`, `Allow`) → body schema → server logs with a request id. Most
# "API bugs" are a status code that lies about what happened.

# %% [markdown]
# ## 11. Best Practices
#
# **Design**
# - Nouns in paths, verbs in methods. Actions only when CRUD genuinely does not fit.
# - Plural collection names; ≤2 levels of nesting.
# - One documented error shape for the entire API.
# - Status codes that tell the truth; never 200-with-error.
# - Cap and document pagination; prefer cursors for large collections.
# - Design for idempotency on every unsafe operation a client might retry.
#
# **Security**
# - Authenticate and **authorise every** endpoint; check ownership server-side.
# - Never trust client-supplied ids, roles, prices or totals.
# - Short-lived tokens; no secrets in URLs (they land in logs and referrers).
# - Rate limit per identity; log security-relevant events with a correlation id.
# - Return 404 (not 403) when revealing existence is itself a leak.
#
# **Operations**
# - `Cache-Control` on everything; `ETag` for cheap revalidation.
# - `Retry-After` with 429/503; `Deprecation`/`Sunset` before removal.
# - Version in the path; additive changes only within a major version.
# - Publish `openapi.json` in CI and diff it — an accidental removal should fail the build.

# %% [markdown]
# ## 12. Summary and Key Takeaways
#
# - HTTP semantics are a **contract**: safe vs idempotent decides what may be
#   retried, prefetched or cached.
# - **401 = unauthenticated, 403 = unauthorised, 409 = state conflict, 422 =
#   semantic validation.** Getting these wrong breaks client error handling.
# - **Statelessness** is what makes horizontal scaling possible.
# - **Pagination**: cursor for scale and stability, offset for small admin tables.
# - **Version the path**, evolve additively, deprecate with headers.
# - One **error format** with a stable machine code beats perfect status codes.
# - **Authentication ≠ authorisation.** BOLA (missing ownership check) is the #1 API
#   vulnerability.
# - **Idempotency keys** make retries safe — and are only useful if persisted
#   atomically with the effect.
# - **Token bucket** rate limiting allows bursts and enforces a rate; it must be
#   shared across instances to mean anything.
# - **OpenAPI in version control, tested in CI** — an untested contract is fiction.

# %% [markdown]
# ## 13. Multiple-Choice Questions
#
# *Answer key: `quizzes/SE07_quiz_answers.md`.*
#
# **Q1.** Which method is safe and idempotent?
# A. POST  B. PATCH  C. GET  D. DELETE
#
# **Q2.** A request with a valid token but insufficient role should return:
# A. 400  B. 401  C. 403  D. 404
#
# **Q3.** `POST /students` that creates a resource should return:
# A. 200 with the body  B. 201 with `Location`  C. 202  D. 204
#
# **Q4.** Cursor pagination is preferred over offset pagination because:
# A. it is easier to implement  B. it stays stable and fast when items are inserted or the offset is large
# C. it allows random page access  D. it requires no index
#
# **Q5.** The OWASP API #1 risk (BOLA) is caused by:
# A. missing TLS  B. authenticating but not checking object ownership
# C. weak passwords  D. verbose errors
#
# **Q6.** `PATCH` is not guaranteed idempotent because:
# A. it uses JSON  B. a partial update may be relative (e.g. "increment")
# C. it requires authentication  D. HTTP forbids it
#
# **Q7.** A 409 is more appropriate than 422 when:
# A. a field is the wrong type  B. the request is well-formed but conflicts with current state
# C. the caller is unauthenticated  D. the body is not JSON
#
# **Q8.** CORS primarily protects:
# A. the server from malicious clients  B. the browser user from cross-origin reads of their session
# C. the API from DDoS  D. tokens from theft in transit
#
# **Q9.** An `Idempotency-Key` is most necessary for:
# A. GET requests  B. payment or enrolment POSTs that clients may retry
# C. static assets  D. OPTIONS preflight
#
# **Q10.** A token bucket with capacity 10 and refill 2/s allows:
# A. exactly 2 requests per second  B. a burst of 10, then 2/s sustained
# C. 10 requests per minute  D. unlimited requests

# %% [markdown]
# ## 14. Short-Answer Questions
#
# 1. Explain the difference between safe and idempotent, with one method that is
#    neither and one that is both.
# 2. Why is server-side session state incompatible with easy horizontal scaling?
#    What replaces it?
# 3. A client retries a `POST /enrollments` three times because of timeouts. Describe
#    what happens with and without an idempotency key.
# 4. Justify 404 over 403 for a resource the caller may not know exists.
# 5. Your `/students` endpoint returns 500 items and the mobile app calls it on every
#    screen open. List three changes and the effect of each.

# %% [markdown]
# ## 15. Scenario-Based Questions
#
# **S1.** A partner integrates with your API and reports "we get 200 but no data".
# You find the endpoint returns `{"error": "not found"}` with 200. Explain the client
# impact, the fix, and the process change that prevents a repeat.
#
# **S2.** Your enrolment endpoint must never double-enrol a student, even under
# retries and concurrent requests. Design the full defence: HTTP contract, database
# constraint, application logic, and the test that proves it.
#
# **S3.** An auditor finds `/students/{id}/grades` lets any authenticated student
# read any other student's grades. Write the incident summary (impact, root cause,
# fix, prevention) in engineering language.
#
# **S4.** You must add a required field to an existing response and remove a
# deprecated one. Sequence the rollout across three releases with headers and
# versioning, and state which change is breaking.
#
# **S5.** A public read API is being scraped, causing 10× normal traffic. Propose a
# layered response (caching, rate limits, quotas, pricing) and state what you would
# *not* do (and why blocking by IP is a poor first move).

# %% [markdown]
# ## 16. Programming Exercises
#
# **P1 (basic).** Add `GET /api/v1/students/{id}/enrollments` to §7.2 with cursor
# pagination, plus tests for empty, one-page and multi-page cases.
#
# **P2 (intermediate).** Implement `PATCH /api/v1/students/{id}` with `If-Match`
# optimistic concurrency: return 412 when the client's ETag is stale, and prove it
# with a two-client test.
#
# **P3 (advanced).** Convert §7.5's in-memory idempotency store to a SQLite-backed
# one with a TTL, written in the **same transaction** as the enrolment insert. Write
# a test that kills the process between calls (simulate by reopening the connection)
# and shows no double enrolment.

# %% [markdown]
# ## 17. Assignment
#
# **Assignment SE07 — API Design Document and Reference Implementation (100 marks)**
#
# | Part | Task | Marks |
# |---|---|---|
# | A | Resource model: URIs, methods, relationships, naming rationale | 15 |
# | B | Contract table for ≥12 operations with success + every error code | 20 |
# | C | Error catalogue: one Problem Details schema, every code documented | 10 |
# | D | Pagination, filtering, sorting and versioning decisions with justification | 10 |
# | E | Security design: authn scheme, authorisation matrix (role × operation), ownership rules | 15 |
# | F | FastAPI implementation with Pydantic models and dependencies | 15 |
# | G | Test suite (≥20 `TestClient` tests) + `openapi.json` committed and asserted | 15 |
#
# **Rubric:** Part B is marked on *completeness of error paths* — a table with only
# success codes scores at most half. Part E must include the BOLA check explicitly.

# %% [markdown]
# ## 18. Further Reading and References
#
# **Specifications**
# - Fielding, R. *Architectural Styles and the Design of Network-based Software
#   Architectures*, PhD dissertation, UC Irvine, 2000. Ch. 5 (REST).
# - RFC 9110 — HTTP Semantics; RFC 9111 — HTTP Caching; RFC 9112 — HTTP/1.1.
# - RFC 9457 — Problem Details for HTTP APIs (obsoletes RFC 7807).
# - RFC 6750 — OAuth 2.0 Bearer Token Usage; RFC 7519 — JSON Web Token (JWT).
# - OpenAPI Specification 3.1 — <https://spec.openapis.org/oas/v3.1.0>
#
# **Books and guides**
# - Richardson, L., Amundsen, M., Ruby, S. *RESTful Web APIs*, O'Reilly, 2013.
# - Masse, M. *REST API Design Rulebook*, O'Reilly, 2011.
# - Google API Improvement Proposals (AIPs) — <https://google.aip.dev/>
# - OWASP API Security Top 10 (2023) — <https://owasp.org/API-Security/>
# - Stripe API reference (study the error object and idempotency docs) —
#   <https://stripe.com/docs/api>
#
# **Next:** `SE08_FastAPI_Development.ipynb` — from API design to a production-shaped
# backend with persistence, auth and tests.
