# Lab 07 — Designing a REST API for Course Enrolment

**Module:** 07 · **Time:** 2.5 hours · **Weight:** 10 marks

## Objectives

1. Design resource-oriented endpoints with correct HTTP semantics.
2. Choose status codes deliberately, including the 401/403/409/422 distinctions.
3. Specify idempotency, pagination, filtering and versioning.
4. Write an OpenAPI specification that documents failures, not just successes.

## Background

Design (do not necessarily implement) the API for a course-enrolment service. It must
support: listing sections, reading one section with occupancy, enrolling, dropping, reading a
student's transcript, and staff reporting. Authentication is a bearer token; roles are
student, faculty, registrar.

## Required tools

- A text editor; optional `httpie`/`curl` for the stretch task.
- Notebook `notebooks/SE07_REST_API_Design.ipynb`.

## Tasks

### Task 1 — Resource model (2 marks)

Identify the resources and their identifiers. Decide which relationships are sub-resources
(`/sections/{id}/enrolments`) and which deserve top-level collections (`/enrolments`). Justify
each choice in one line. Reject at least one tempting verb-based endpoint and say why.

### Task 2 — Endpoint table (2 marks)

Produce a table with: method, path, purpose, request body, success status, error statuses,
and idempotency. Include `Location` headers where a 201 is returned. Cover at minimum:

```
GET    /api/v1/sections?term=&page=&page_size=
GET    /api/v1/sections/{section_id}
POST   /api/v1/enrolments
DELETE /api/v1/enrolments/{enrolment_id}
GET    /api/v1/students/me/transcript
GET    /api/v1/reports/occupancy        (staff only)
```

### Task 3 — Status-code decisions (2 marks)

For each situation, state the status and one sentence of justification:

1. no `Authorization` header;
2. valid token, student calls the occupancy report;
3. enrol in a section that is full;
4. enrol twice in the same section;
5. `page_size=5000`;
6. body contains `{"section_id": "CS201-A", "role": "faculty"}`;
7. drop an enrolment that was already dropped;
8. a valid request hits an unhandled database error.

### Task 4 — Idempotency (1 mark)

POST `/enrolments` is not idempotent by default. Specify the `Idempotency-Key` contract:
which header, what is stored, for how long, and what a replay returns. Explain what happens if
the first request is still in flight when the client retries.

### Task 5 — Errors and pagination (2 marks)

1. Write the problem+json body for the "section full" case, with `type`, `title`, `status`,
   `detail`, `instance`.
2. Specify pagination for the sections list, including the maximum page size and the
   response envelope. State one behaviour of offset pagination under concurrent inserts and
   how a cursor would fix it.

### Task 6 — OpenAPI (1 mark)

Write the OpenAPI 3.1 fragment for `POST /enrolments` including: security scheme, request
schema with `additionalProperties: false`, 201 with `Location`, and 401/403/404/409/422
responses with problem+json. Validate it (for example by loading it into a FastAPI app with
`/docs`, or with an OpenAPI validator).

## Expected results

| Artefact | Quality bar |
|---|---|
| Resource model | nouns, correct sub-resource nesting, one rejected verb endpoint |
| Endpoint table | complete, with idempotency column |
| Status decisions | all eight correct with reasoning (401 vs 403 especially) |
| Idempotency contract | storage, TTL, replay semantics, in-flight case |
| Error + pagination | valid problem+json; bounded page size; concurrency note |
| OpenAPI fragment | valid, includes security and failure responses |

## Testing instructions

If you implement the stretch task, verify with:

```bash
curl -i -X POST localhost:8000/api/v1/enrolments -H "Authorization: Bearer $T" \
     -H "Idempotency-Key: abc123" -d '{"section_id":"CS201-A"}' -H 'Content-Type: application/json'
```

Re-run the same command and confirm the response is the *same enrolment*, not a second one.

## Deliverables

`api-design.md` with all six tasks, plus `openapi.yaml` for Task 6.

## Assessment criteria

| Criterion | Marks |
|---|---|
| Resource model idiomatic and justified | 2 |
| Endpoint table complete and consistent | 2 |
| Status codes all correct with reasoning | 2 |
| Idempotency contract addresses the in-flight case | 1 |
| Problem+json valid; pagination bounded with a concurrency note | 2 |
| OpenAPI valid and includes failures | 1 |

## Extension activities

1. Implement the API in FastAPI and verify each status code from Task 3 with a test.
2. Add conditional requests (`ETag` on the section resource) and show a 304 response.
3. Design a v2 that renames `section_id` to `section` without breaking v1 clients.
