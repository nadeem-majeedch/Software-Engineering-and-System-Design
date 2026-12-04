# Quiz 07 — REST API Design

**Module 07 · 10 MCQs + 5 scenario questions · 20 minutes · Open book**

## Part A — Multiple choice

**1.** Which method is safe but not idempotent?
(a) GET (b) PUT (c) POST (d) none — safe implies idempotent for these methods

**2.** Repeating an identical `PUT /courses/CS201` request should:
(a) create a duplicate (b) have the same effect as one request (c) always return 409 (d) return
500

**3.** A request with a valid token but insufficient role should return:
(a) 400 (b) 401 (c) 403 (d) 404

**4.** `POST /enrolments` for a full section should return:
(a) 200 with `{"success": false}` (b) 409 (c) 500 (d) 302

**5.** `page_size=5000` should be:
(a) honoured (b) rejected or capped with a documented maximum (c) ignored silently (d) converted
to a cursor

**6.** `422` means:
(a) the syntax is malformed (b) the payload is well-formed but semantically invalid (c) the
resource is gone (d) the server failed

**7.** An `Idempotency-Key` on POST protects against:
(a) SQL injection (b) duplicate side effects when a client retries (c) slow clients (d) cache
poisoning

**8.** `Location` on a 201 response tells the client:
(a) the server's timezone (b) the URI of the created resource (c) the API version (d) the rate
limit

**9.** Offset pagination can:
(a) never miss rows (b) skip or duplicate rows when data changes between pages (c) replace sorting
(d) remove the need for a maximum page size

**10.** Adding a new optional field to a JSON response is:
(a) a breaking change requiring v2 (b) normally backward compatible (c) forbidden by REST
(d) only allowed with a header

## Part B — Scenario questions

**B1.** A client retries `POST /orders` three times after timeouts and is charged twice. Describe
the mechanism that should have prevented it, what the server stores, and what the third response
should contain.

**B2.** Design the endpoints for "a student drops a course". Give the method, path, success and
error statuses, and explain why `DELETE /enrolments/{id}` is better than
`POST /students/{id}/drop`.

**B3.** Your API returns `500` with a stack trace for a duplicate email. Explain what is wrong at
three levels: status code, error body, and information disclosure.

**B4.** You must change a field name from `section_id` to `section` in responses. Describe two
strategies, and state which you would choose for 50 institutional clients and why.

**B5.** A colleague wants `GET /reports/occupancy` to require a body with the term and faculty.
Explain why this is problematic and give two alternatives.
