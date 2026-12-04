# Quiz 10 — Microservices Architecture

**Module 10 · 10 MCQs + 5 scenario questions · 20 minutes · Open book**

## Part A — Multiple choice

**1.** The strongest reason to adopt microservices is:
(a) faster code (b) independent deployment and scaling for separate teams/capabilities
(c) fewer bugs (d) cheaper infrastructure

**2.** The defining data rule of microservices is:
(a) one shared database (b) database per service, no cross-service table access (c) one schema per
team (d) no database

**3.** A saga exists because:
(a) HTTP is slow (b) distributed transactions across services are impractical, so local
transactions need compensations (c) queues are unreliable (d) it is faster than ACID

**4.** A compensating action must be:
(a) optional (b) idempotent and retriable (c) synchronous (d) undocumented

**5.** A circuit breaker protects against:
(a) slow clients (b) repeatedly calling a failing dependency (c) too many database indexes
(d) large payloads

**6.** An idempotency key is required on:
(a) GET requests (b) retried state-changing requests (c) static assets (d) health checks

**7.** "Database per service" primarily enables:
(a) faster joins (b) independent schema evolution and deployment (c) cheaper storage (d) strong
consistency everywhere

**8.** An outbox table solves:
(a) slow queries (b) losing an event between committing state and publishing it (c) schema
migrations (d) authentication

**9.** A gateway that contains business orchestration for every workflow is:
(a) best practice (b) a distributed monolith in disguise (c) required by REST (d) a service mesh

**10.** Contract tests are valuable because they:
(a) replace all unit tests (b) catch a changed field between a consumer and provider without a
full environment (c) measure performance (d) test the database

## Part B — Scenario questions

**B1.** You are asked to split a working monolith into microservices for a team of four with a
three-month deadline. Give your answer, with two conditions under which you would change it.

**B2.** Checkout reserves stock, charges the card, then confirms. Charging succeeds but confirming
fails. Describe the compensations, their order, and what the customer sees meanwhile.

**B3.** A service calls a dependency that has become slow (2 s instead of 20 ms). Explain the
cascade that follows without a timeout, and the two mechanisms that stop it.

**B4.** Your order service reads product data directly from the product service's database "for
speed". Explain two consequences and the change you would make.

**B5.** What does "eventual consistency" mean for a user interface, and give one design rule for
showing it honestly?
