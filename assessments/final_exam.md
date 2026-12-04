# Final Examination

**Software Engineering and System Design · 2 hours · 100 marks · Closed book (one A4 handwritten sheet permitted)**

Answer all questions. Section A: 10 marks. Section B: 30 marks. Section C: 60 marks.
The marking guide is in `assessments/rubrics/final_exam_marking_guide.md` (instructor access only).

---

## Section A — Multiple choice (10 × 1 mark)

**A1.** A non-functional requirement must contain:
(a) a priority (b) a measure and a load or condition (c) a use case (d) a class diagram

**A2.** The V-model pairs:
(a) each development phase with a test level (b) sprints with releases (c) risks with budgets
(d) classes with tables

**A3.** Which is an LSP violation?
(a) A subclass adding a new method (b) A subclass strengthening a precondition
(c) A subclass overriding with the same contract (d) A class implementing two interfaces

**A4.** The main cost of the Observer pattern is:
(a) memory (b) coupling subjects to concrete listeners (c) error isolation and ordering across
listeners (d) slow construction

**A5.** `409 Conflict` is correct when:
(a) the payload is malformed (b) the resource is missing (c) the request is valid but conflicts
with current state (d) the caller is unauthenticated

**A6.** 100 % statement coverage guarantees:
(a) correctness (b) that every line ran, nothing more (c) 100 % mutation score (d) no defects

**A7.** In hexagonal architecture, ports are owned by:
(a) the framework (b) the domain/application (c) the database driver (d) the test suite

**A8.** A saga is used because:
(a) it is faster than ACID (b) distributed transactions across services are impractical
(c) it removes the need for idempotency (d) queues require it

**A9.** During a network partition, CAP requires a choice between:
(a) latency and cost (b) consistency and availability (c) durability and throughput
(d) sharding and replication

**A10.** A token bucket with rate 10/s and capacity 20 allows:
(a) 10/s with no bursts (b) a burst of 20 then 10/s sustained (c) unlimited bursts (d) 20/s sustained

---

## Section B — Short answers (5 × 6 marks)

**B1.** Explain the difference between verification and validation, and give one activity for each
in a project that builds an enrolment system.

**B2.** State Little's Law. A service handles 800 req/s at 25 ms. How many concurrent requests must
it support, and what changes if latency rises to 200 ms at the same throughput?

**B3.** Explain why a `POST` endpoint that creates an order should accept an `Idempotency-Key`, what
the server stores, and what a replay must return.

**B4.** Distinguish authentication from authorisation, and explain why the role must come from a
verified token rather than the request body (name the attack).

**B5.** Explain the difference between scalability, availability, reliability and performance, using
one concrete measurement for each.

---

## Section C — Design problems (2 × 30 marks)

### C1 — Architecture comparison (30 marks)

A university wants a **thesis supervision tracker** (students, supervisors, milestones, meetings,
risk flags). Requirements: confidentiality of supervision notes; availability during submission
deadlines; the ability to add milestone templates without redeploying; 400 users; two developers.

(a) Write four quality-attribute scenarios with measures. **(8)**
(b) Propose two architectures (one must be a modular monolith) and compare them against those
scenarios in a table. **(10)**
(c) Choose one and justify it, naming the attribute you sacrifice and the cost you accept. **(6)**
(d) Write one ADR in full (context, decision, consequences, two alternatives). **(6)**

### C2 — Scale and failure (30 marks)

An exam-results portal releases results to 40 000 students at one moment. Each student loads a
transcript (~20 KB) and a results page (~60 KB) within 10 minutes; afterwards traffic falls to
100 req/s for a week.

(a) Estimate requests/s and egress/s during the release, stating every assumption. **(8)**
(b) Design the read path (CDN, cache, database) and state what may and may not be cached. **(8)**
(c) Identify the first two bottlenecks with numbers, and the cheapest fix for each. **(8)**
(d) Describe two failure scenarios, the user-visible symptom, and the mitigation. **(6)**

---

## Formula and reference sheet (provided, not permitted to be extended)

- Little's Law: `concurrency = throughput × latency`
- Availability of n serial dependencies: product of individual availabilities
- Quorum overlap: `R + W > N`
- Storage/year = daily writes × 365 × record size
- 1 day = 86 400 s; 99.9 % availability ≈ 43 min/month downtime
- Latency orders of magnitude: memory 100 ns, SSD 16 µs, same-DC RTT 0.5 ms,
  cross-continent 60–150 ms

## Instructions to candidates

1. Answer Section A on the answer sheet; Sections B and C in the booklet.
2. Show arithmetic for every estimate; unlabelled assumptions lose marks.
3. Where a question asks you to choose, state the cost of your choice.
4. Diagrams may be hand-drawn and must be labelled (actors, components, arrows with protocols).
