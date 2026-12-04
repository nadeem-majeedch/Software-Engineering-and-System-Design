# REST API Reference

## 1. HTTP methods and their contracts

| Method | Safe | Idempotent | Body | Typical status |
|---|---|---|---|---|
| GET | yes | yes | no | 200, 304, 404 |
| HEAD | yes | yes | no | same as GET, no body |
| POST | no | **no** | yes | 201 + Location, 200, 409, 422 |
| PUT | no | **yes** | yes (full representation) | 200, 201, 204 |
| PATCH | no | not guaranteed | yes (partial) | 200, 204, 409 |
| DELETE | no | **yes** | optional | 204, 404 |

**Idempotent** means *N identical requests have the same effect as one*. It does not mean
the response is identical (a repeated DELETE may return 404). This matters because
networks retry: if POST is not idempotent, a retry can create a duplicate order — which is
why POST endpoints that create resources take an `Idempotency-Key`.

## 2. Status codes you should actually use

| Code | Meaning | When |
|---|---|---|
| 200 | OK | successful GET/PUT/PATCH with a body |
| 201 | Created | POST that created a resource; include `Location` |
| 202 | Accepted | work queued, not yet done |
| 204 | No Content | success with nothing to return |
| 301/308 | Moved Permanently | URL changed; 308 preserves the method |
| 304 | Not Modified | conditional GET (`If-None-Match`) |
| 400 | Bad Request | malformed syntax (not validation) |
| 401 | Unauthorized | **not authenticated**; include `WWW-Authenticate` |
| 403 | Forbidden | authenticated but not allowed |
| 404 | Not Found | resource absent — or hidden from this caller |
| 405 | Method Not Allowed | wrong verb; include `Allow` |
| 409 | Conflict | state conflict: duplicate, full, version mismatch |
| 412 | Precondition Failed | `If-Match` version check failed |
| 415 | Unsupported Media Type | wrong `Content-Type` |
| 422 | Unprocessable Content | well-formed but semantically invalid |
| 429 | Too Many Requests | rate limited; include `Retry-After` |
| 500 | Internal Server Error | unhandled server fault |
| 502/503/504 | Bad Gateway / Unavailable / Timeout | upstream problems |

**401 vs 403** is the most commonly wrong pair: 401 means "I do not know who you are",
403 means "I know who you are and you may not do this".

## 3. Resource design

```
GET    /api/v1/courses                 list (paginated)
POST   /api/v1/courses                 create
GET    /api/v1/courses/{code}          read one
PUT    /api/v1/courses/{code}          replace
PATCH  /api/v1/courses/{code}          partial update
DELETE /api/v1/courses/{code}          delete
GET    /api/v1/courses/{code}/sections sub-resource
POST   /api/v1/enrolments              create an enrolment (relationship resource)
```

Rules: nouns not verbs (`/enrolments`, not `/enrol`); plural collections; lowercase with
hyphens; no file extensions; no verbs in paths (except genuine actions that are not CRUD,
e.g. `POST /orders/{id}/cancel`); filter with query parameters, not path segments.

## 4. Pagination, filtering, sorting

```
GET /api/v1/students?page=2&page_size=50&sort=-created_at&programme=BS-CS
```

| Style | Response |
|---|---|
| Offset | `{"items": [...], "page": 2, "page_size": 50, "total": 1200}` |
| Cursor | `{"items": [...], "next_cursor": "eyJpZCI6MTIzfQ"}` |

Offset pagination is simple but skips/duplicates rows when data changes and degrades on
large offsets. Cursor pagination is stable and fast; it cannot jump to a page number.
**Choose by whether the client needs random access.**

Always cap `page_size` (e.g. 100) — unbounded page sizes are a denial-of-service vector.

## 5. Errors: RFC 9457 problem details

```json
{
  "type": "https://api.example.edu/problems/sectionfull",
  "title": "Conflict",
  "status": 409,
  "detail": "section CS201-A is full",
  "instance": "/api/v1/sections/CS201-A/enrolments"
}
```

Content type `application/problem+json`. One error shape for the whole API, with a stable
`type` URI the client can branch on. Never return 200 with `{"success": false}` — proxies,
monitoring and client libraries all interpret the status line.

## 6. Versioning

| Strategy | Example | Trade-off |
|---|---|---|
| URI path | `/api/v1/...` | visible, cache-friendly, simple routing; URL churn |
| Header | `Accept: application/vnd.x.v2+json` | clean URLs; invisible in logs |
| Query | `?version=2` | easy; pollutes the cache key |

Pick one, document it, and define what a breaking change is: removing/renaming a field,
changing a type, adding a required parameter, changing status codes. **Additive changes are
not breaking** — add fields freely, never remove them without a version.

## 7. Caching and conditional requests

```
Cache-Control: public, max-age=60
ETag: "v7-abc123"
```

`GET` with `If-None-Match` → `304 Not Modified` saves bandwidth and is the cheapest
performance win available on read-heavy endpoints.

## 8. Security checklist

- [ ] TLS everywhere; HSTS
- [ ] Authentication on every non-public route; authorisation per object (not just per role)
- [ ] Never trust a client-supplied identity (`user_id`, `role`) — derive from the token
- [ ] Validate and bound every input: length, range, enum, content type
- [ ] Reject unknown fields (`extra="forbid"`) to stop mass assignment
- [ ] Rate limit per credential and per IP; return 429 with `Retry-After`
- [ ] No secrets or stack traces in responses
- [ ] CORS allow-list, not `*` with credentials
- [ ] Log identifiers, never passwords or tokens
- [ ] Idempotency keys on money-moving POSTs

## 9. OpenAPI

FastAPI generates it from types; keep it honest: response models, examples, error
responses, and security schemes. A spec that documents 200 only is a spec that lies about
every failure.

## 10. Testing an API

| Test | What it proves |
|---|---|
| Happy path per endpoint | wiring and serialisation |
| Validation failure → 422 with field path | input contract |
| Missing token → 401; wrong role → 403 | security |
| Duplicate create → 409 | state rules |
| Unknown id → 404 | error mapping |
| Pagination boundaries | no off-by-one |
| Idempotency-Key replay → same result | retry safety |
