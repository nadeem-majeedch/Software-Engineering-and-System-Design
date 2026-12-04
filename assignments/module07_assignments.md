# Module 07 — Assignments

---

## Assignment 7.1 — API Specification for a Library Lending Service (basic)

**Time:** 3 hours · **CLO5** · **Deliverable:** `a71_spec.md` + `openapi.yaml`

### Tasks

1. **Resources (2 marks).** Model books, copies, members and loans. Choose identifiers, and state
   which relationships are sub-resources and why.
2. **Endpoints (3 marks).** A table for at least eight endpoints: method, path, purpose, request,
   success status, error statuses, idempotency. Include borrowing, returning, and a member's
   current loans.
3. **Semantics (2 marks).** Decide and justify the status for: borrowing an unavailable copy;
   returning an already-returned loan; a member exceeding their limit; a malformed loan id; an
   expired token.
4. **Errors + pagination (2 marks).** problem+json for the "limit exceeded" case; a pagination
   scheme for the loans list with a maximum page size.
5. **OpenAPI (1 mark).** Valid fragment for `POST /loans` with security and 4xx responses.

### Rubric

| Criterion | Marks | Full marks |
|---|---|---|
| Resources and identifiers | 2 | justified nesting |
| Endpoint table | 3 | complete, consistent, idempotency stated |
| Status semantics | 2 | correct and reasoned |
| Errors + pagination | 2 | valid shape; bounded page size |
| OpenAPI | 1 | valid, includes failures |

---

## Assignment 7.2 — Design a Versioned API and Its Migration (advanced)

**Time:** 4–5 hours · **CLO5** · **Deliverable:** `a72/` + `a72_plan.md`

### Scenario

Your `/api/v1/enrolments` returns `section_id`. The domain is being restructured: sections become
`sections` with a `term` and a `course`, and clients must eventually read `section: {id, term,
course}`. There are 40 client integrations, three of them institutional and slow to upgrade.

### Tasks

1. **Compatibility analysis (2 marks).** Classify the change: breaking or not, and for whom. List
   every client-visible difference.
2. **Strategy (3 marks).** Propose two migration strategies (e.g. additive field + sunset, or v2
   with a compatibility layer). Compare on client effort, server effort, and risk.
3. **Specification (2 marks).** Write the v2 endpoint (or the additive change) in OpenAPI with
   deprecation metadata, including a sunset header.
4. **Implementation sketch (2 marks).** Implement both fields for the transition period with a test
   proving v1 clients still work.
5. **Communication (1 mark).** Write the deprecation notice: what changes, when, what the client
   must do, and how you will detect clients still on the old shape.

### Rubric

| Criterion | Marks | Full marks |
|---|---|---|
| Compatibility analysis | 2 | per-client-type reasoning |
| Strategy comparison | 3 | risk and effort quantified |
| Specification | 2 | deprecation metadata and sunset |
| Transition implementation | 2 | both shapes served, tested |
| Notice | 1 | actionable, with detection |

### Extension

Add a usage metric per client version and describe the alert that fires when an old version's
traffic stops falling.
