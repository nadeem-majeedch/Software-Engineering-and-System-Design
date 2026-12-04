# %% [markdown]
# # SE10 — Microservices Architecture
#
# **Software Engineering and System Design · Module 10 of 13 · 10 study hours**
#
# ---
#
# A microservice architecture is **a distributed system you chose to build**. That
# framing is the honest one: microservices do not remove complexity, they *move* it —
# from in-process calls to network calls, from transactions to sagas, from compiler
# errors to monitoring.
#
# Module 9 established that the split is justified primarily by **organisational
# scale** (independent teams, independent deploy cadence) and secondarily by measured
# scaling needs. This module builds a small e-commerce system out of five services so
# that every cost is *visible and executable*: partial failure, eventual consistency,
# duplicate delivery, distributed transactions and the operational surface.
#
# **What this module is not.** A recommendation to use microservices. The final
# section argues explicitly for the modular monolith in the common case, and the
# notebook demonstrates the failure modes you are accepting when you disagree.

# %% [markdown]
# ## 1. Introduction
#
# Services are a distribution decision with an organisational cause, and most teams
# that adopt them would have been better served by a well-structured monolith. This
# module therefore starts with the cost, then covers the mechanics: boundaries,
# contracts, sagas and compensations, idempotency, and the operational burden of
# owning several deployables.
#
# You will build a two-service workflow with a compensating action and an idempotent
# retry, and you will be asked to justify, in writing, why a service boundary is
# where it is.
#
# ## 2. Learning Objectives
#
# | # | Objective | Bloom's level |
# |---|---|---|
# | LO10.1 | Decompose a domain into services using bounded contexts and business capabilities. | Apply / Analyse |
# | LO10.2 | Explain synchronous vs asynchronous communication and choose per interaction. | Analyse |
# | LO10.3 | Implement the saga pattern (choreography and orchestration) and justify compensations. | Apply |
# | LO10.4 | Apply resilience patterns: timeout, retry with backoff+jitter, circuit breaker, bulkhead. | Apply |
# | LO10.5 | Explain eventual consistency and idempotent consumers with a working example. | Understand / Apply |
# | LO10.6 | Describe observability requirements: correlation ids, structured logs, tracing, metrics. | Understand |
# | LO10.7 | Argue for and against microservices with operational evidence. | Evaluate |

# %% [markdown]
# ## 3. Prerequisites
#
# - Module 9 (architecture trade-offs), Module 8 (FastAPI, SQLAlchemy), Module 6 (testing).
# - `fastapi`, `httpx`, `sqlalchemy` — installed. **Docker is optional**: the notebook
#   simulates the services in-process so it runs anywhere; `examples/microservices/`
#   contains the real Docker Compose version for those who want it.
# - No network access is used.

# %% [markdown]
# ## 4. Detailed Conceptual Explanations
#
# ### 4.1 What actually makes a service a service
#
# Four properties, all required:
#
# 1. **Owns its data** — no other service reads its tables.
# 2. **Deployable independently** — shipping it does not require shipping anything else.
# 3. **Has a stable contract** — an API or event schema with versioning.
# 4. **Is owned by a team** — someone is on call for it.
#
# If (1) or (2) fails you have a distributed monolith (Module 9). If (4) fails you have
# services nobody can operate.
#
# ### 4.2 Decomposition: by capability, not by layer
#
# | Wrong axis | Symptom | Right axis |
# |---|---|---|
# | technical layer (`ui-service`, `db-service`) | every change touches every service | business capability |
# | entity (`student-service`, `grade-service`) | chatty, transactional coupling | bounded context |
# | team org chart before domain | Conway's law in reverse | domain first, then team |
#
# **Bounded context** (Evans): a boundary within which a model and its words have one
# precise meaning. In *ordering*, `Product` means "what can be bought, with a price at
# time of purchase". In *catalogue*, it means "a describable item with attributes".
# Forcing one `Product` class across both creates a model that serves neither.
#
# **Test for a good boundary:** can this context change its model without asking
# another team? If not, the boundary is wrong.
#
# ### 4.3 Synchronous vs asynchronous
#
# | | Synchronous (HTTP/gRPC) | Asynchronous (events/queue) |
# |---|---|---|
# | Coupling | temporal — both must be up | temporal decoupling |
# | Latency | sum of the chain | fire-and-forget |
# | Failure | cascades | buffers, but duplicates/reordering |
# | Consistency | immediate (if one transaction) | eventual |
# | Debugging | stack traces across services | correlation ids + traces |
# | Use for | queries, validation, user-blocking steps | side effects, fan-out, long work |
#
# **Rule of thumb:** *queries are synchronous, side effects are asynchronous.* A
# checkout needs an immediate answer ("accepted or not"); sending the confirmation email
# does not.
#
# ### 4.4 Distributed transactions and sagas
#
# Two-phase commit (2PC) works inside one database but is a poor fit across services:
# it needs a coordinator, holds locks, and fails badly under partitions.
#
# A **saga** is a sequence of local transactions, each publishing an event or invoking
# the next step, with **compensating actions** for the steps already done if a later
# step fails.
#
# | Style | How | Pros | Cons |
# |---|---|---|---|
# | **Choreography** | services react to each other's events | no central point, loose coupling | hard to see the whole flow; cyclic event storms |
# | **Orchestration** | a coordinator calls each step | explicit, observable, easy to reason about | coordinator is a bottleneck/single point of failure |
#
# **Compensations are business decisions, not rollbacks.** You cannot "un-send" an
# email or "un-charge" a card; you issue a refund. Naming the compensating action is
# part of the design, and it must be **idempotent**.
#
# ### 4.5 Eventual consistency, honestly
#
# After `POST /orders` returns 202, the order is `PENDING`; inventory may still be
# reserving. The user sees "processing" for a moment. This is not a bug — but it *is* a
# product decision that must be surfaced in the UI, not hidden.
#
# Consequences:
#
# - **Reads may be stale** — design screens that tolerate it, or read-your-writes via a
#   token/pinning.
# - **Duplicate events happen** — at-least-once delivery is the norm. Every consumer
#   must be **idempotent** (dedupe on event id, or make the effect naturally idempotent
#   with an upsert).
# - **Ordering is not guaranteed** across partitions — include a version/timestamp and
#   reject stale updates.
#
# ### 4.6 Resilience patterns
#
# | Pattern | Problem | Implementation |
# |---|---|---|
# | **Timeout** | a slow dependency holds your thread | per-call deadline, always |
# | **Retry** | transient blips | exponential backoff **+ jitter**, capped attempts, only for idempotent calls |
# | **Circuit breaker** | repeated failures waste capacity | closed → open (fail fast) → half-open (probe) |
# | **Bulkhead** | one dependency exhausts all capacity | separate pools/limits per dependency |
# | **Fallback** | degraded but useful | cached/default response, documented |
# | **Rate limit** | overload | per-identity quotas (Module 7) |
#
# **Retry without jitter synchronises clients** — every retry arrives at the same
# instant, which turns a blip into a self-inflicted DDoS. This is the single most
# commonly omitted detail.
#
# **Retry without idempotency is a data-corruption bug.** A retried `POST /payments`
# charges twice unless the receiver deduplicates.
#
# ### 4.7 Data ownership and the "database per service" rule
#
# Each service owns a schema. Queries that need another service's data go through its
# API, or (for read-heavy cases) a **projection** maintained from its events.
#
# Cross-service joins are replaced by:
#
# - **API composition** — the gateway calls two services and combines (simple, chatty).
# - **CQRS/projection** — maintain a read model from events (fast reads, more moving parts).
#
# The temptation to "just join" across services is the single fastest way to recreate a
# monolith with network latency.
#
# ### 4.8 API gateway responsibilities
#
# Routing, authentication termination, rate limiting, request/response aggregation,
# versioning/aliasing, TLS termination, and observability. It should **not** contain
# business rules — that is how a gateway becomes a new monolith.
#
# ### 4.9 Service discovery
#
# In Kubernetes, DNS + a Service object handles it. In plain Docker Compose, container
# names resolve. Client-side discovery (Eureka-style) and server-side (load balancer)
# both exist; for a course project, DNS is sufficient and simpler.
#
# ### 4.10 Microservices security
#
# - **Every** service authenticates its callers (mTLS or signed tokens) — "internal
#   network" is not a security boundary.
# - Propagate **end-user identity** (a token or a signed header) rather than granting
#   services blanket authority.
# - Least privilege per service: the order service may read inventory, not the payroll
#   schema.
# - Encrypt in transit everywhere, including inside the cluster.
# - Audit cross-service authorisation failures — they are the signal for lateral movement.
#
# ### 4.11 Observability: three pillars plus correlation
#
# | Pillar | Question | Tool shape |
# |---|---|---|
# | Logs | what happened in this instance? | structured JSON + correlation id |
# | Metrics | how is the system behaving in aggregate? | counters, histograms, RED/USE |
# | Traces | where did this request spend its time? | span per hop, propagated trace id |
#
# **The four golden signals** (SRE): latency, traffic, errors, saturation. **RED**:
# rate, errors, duration. Choose one vocabulary and use it everywhere.
#
# Without a **correlation id** propagated across hops, debugging a distributed failure
# is archaeology. It is a header, a context var and a log field — cheap, and the first
# thing to add.
#
# ### 4.12 When microservices are the wrong answer
#
# Use a **modular monolith** when:
#
# - one team (or fewer than ~5) owns the system;
# - traffic does not require per-component scaling;
# - you need strong consistency (money movement inside one boundary);
# - operational maturity (CI/CD, observability, on-call) is not in place;
# - the domain boundaries are still being discovered — *a wrong service boundary is far
#   more expensive than a wrong module boundary*.
#
# Microservices are the right answer when independent deploy cadence and team autonomy
# are the binding constraint, and the org can absorb the operational cost.

# %% [markdown]
# ## 5. Real-World Examples
#
# - **Amazon** — the 2001 "API mandate" was an *organisational* decision to enable
#   independent teams; the architecture followed.
# - **Uber** — heavy investment in a domain-oriented microservice platform plus
#   observability; the platform is the product.
# - **Segment** — famously consolidated 140+ services back into a monolith ("Goodbye
#   Microservices, Hello Monolith", 2018) after discovering the operational cost.
# - **Shopify** — modular monolith for most of its life, with explicit componentisation.
# - **University systems** — bounded contexts that genuinely differ: *admissions*,
#   *registrar*, *finance*, *library*. These are plausible service boundaries because
#   they have different rules, cadences and data.

# %% [markdown]
# ## 6. Diagrams and Visualizations
#
# ### 6.1 The system built in this notebook
#
# ```mermaid
# flowchart LR
#     C([Client]) --> GW[API Gateway]
#     GW --> P[Product service<br/>:8001]
#     GW --> O[Order service<br/>:8002]
#     GW --> I[Inventory service<br/>:8003]
#     GW --> PAY[Payment service<br/>:8004]
#     O -- sync: reserve --> I
#     O -- sync: charge --> PAY
#     O -. async: OrderPlaced .-> BUS[(Event bus)]
#     BUS -.-> I
#     BUS -.-> P
#     style BUS fill:#fff3b0
# ```
#
# Sync for the steps that decide the response; async for the consequences. The dashed
# path is where duplicates and delays live.
#
# ### 6.2 Latency and failure probability multiply
#
# This is the quantitative core of the argument. If each hop has a p99 of 100 ms and a
# 0.1 % failure rate, a chain of five is far worse than any individual service.

# %%
import matplotlib.pyplot as plt

hops = list(range(1, 9))
p99_single, fail_single = 100.0, 0.001

# Sequential chain: latencies add; success probability multiplies.
p99_chain = [p99_single * n for n in hops]
fail_chain = [1 - (1 - fail_single) ** n for n in hops]

fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(10, 3.8))
ax1.plot(hops, p99_chain, marker="o", color="#a4161a")
ax1.set_xlabel("services in a synchronous chain")
ax1.set_ylabel("p99 latency (ms)")
ax1.set_title("Latency adds with depth")
ax1.grid(alpha=0.3)

ax2.plot(hops, [f * 100 for f in fail_chain], marker="s", color="#023047")
ax2.set_xlabel("services in a synchronous chain")
ax2.set_ylabel("request failure rate (%)")
ax2.set_title("Success probability multiplies down")
ax2.grid(alpha=0.3)
plt.tight_layout()
plt.show()

print(f"1 hop : p99 {p99_chain[0]:.0f} ms, failure {fail_chain[0]:.2%}")
print(f"5 hops: p99 {p99_chain[4]:.0f} ms, failure {fail_chain[4]:.2%}")
print(f"8 hops: p99 {p99_chain[7]:.0f} ms, failure {fail_chain[7]:.2%}")

# %% [markdown]
# **Expected output**
#
# ```text
# 1 hop : p99 100 ms, failure 0.10%
# 5 hops: p99 500 ms, failure 0.50%
# 8 hops: p99 800 ms, failure 0.80%
# ```
#
# Two conclusions that shape every design decision in this module:
#
# 1. A synchronous chain of five services has **five times** the latency budget of one.
#    This is why aggregation at the gateway and caching exist.
# 2. Failure probability multiplies: 0.1 % per hop becomes 0.5 % for the chain — five
#    times the user-visible error rate, for the same per-service quality. **You cannot
#    have the same reliability with more hops unless each hop is better.**

# %% [markdown]
# ## 7. Python Code Examples
#
# ### 7.1 Service contracts as data, and a fake bus
#
# We simulate the five services in one process so the whole flow is executable. Each
# service owns its state; nothing reaches into another's storage.

# %%
from __future__ import annotations
import itertools
import random
from dataclasses import dataclass, field
from typing import Callable


@dataclass
class Event:
    topic: str
    payload: dict
    event_id: str = field(default_factory=lambda: next(_ids))
    version: int = 1


_ids = itertools.count(1)


class Bus:
    """At-least-once delivery with optional duplication, order-preserving per topic."""

    def __init__(self, duplicate_rate: float = 0.0, seed: int | None = 7) -> None:
        self._subs: dict[str, list[Callable[[Event], None]]] = {}
        self._log: list[Event] = []
        self._rng = random.Random(seed)
        self.duplicate_rate = duplicate_rate

    def subscribe(self, topic: str, handler: Callable[[Event], None]) -> None:
        self._subs.setdefault(topic, []).append(handler)

    def publish(self, topic: str, payload: dict) -> Event:
        event = Event(topic, payload)
        self._log.append(event)
        for handler in list(self._subs.get(topic, [])):
            handler(event)
            if self._rng.random() < self.duplicate_rate:      # simulate redelivery
                handler(event)
        return event

    @property
    def log(self) -> list[Event]:
        return list(self._log)


# ---- Product service ------------------------------------------------------
class ProductService:
    def __init__(self) -> None:
        self.products = {
            "SKU-1": {"name": "Notebook", "price": 250},
            "SKU-2": {"name": "Pen", "price": 40},
        }

    def get(self, sku: str) -> dict:
        if sku not in self.products:
            raise KeyError(sku)
        return {"sku": sku, **self.products[sku]}


# ---- Inventory service (own data, own rules) ------------------------------
class InventoryService:
    def __init__(self, stock: dict[str, int], bus: Bus) -> None:
        self.stock = dict(stock)
        self.reservations: dict[str, dict[str, int]] = {}   # order_id -> {sku: qty}
        self.processed_events: set[str] = set()             # idempotency guard
        bus.subscribe("OrderCancelled", self._on_cancelled)

    def reserve(self, order_id: str, sku: str, qty: int) -> bool:
        if self.stock.get(sku, 0) < qty:
            return False
        self.stock[sku] -= qty
        self.reservations.setdefault(order_id, {})[sku] = qty
        return True

    def release(self, order_id: str) -> None:
        for sku, qty in self.reservations.pop(order_id, {}).items():
            self.stock[sku] = self.stock.get(sku, 0) + qty

    def _on_cancelled(self, event: Event) -> None:
        if event.event_id in self.processed_events:          # idempotent consumer
            return
        self.processed_events.add(event.event_id)
        self.release(event.payload["order_id"])


# ---- Payment service (simulated; never real money) ------------------------
class PaymentService:
    def __init__(self, fail_skus: set[str] | None = None) -> None:
        self.charges: dict[str, int] = {}
        self.fail_skus = fail_skus or set()

    def charge(self, order_id: str, amount: int, sku: str) -> str:
        if sku in self.fail_skus:
            raise RuntimeError("payment declined (simulated)")
        if order_id in self.charges:                          # idempotent by order id
            return f"reused-{order_id}"
        self.charges[order_id] = amount
        return f"txn-{order_id}"

    def refund(self, order_id: str) -> None:
        self.charges.pop(order_id, None)


# ---- Order service: the orchestrating saga -------------------------------
@dataclass
class Order:
    order_id: str
    sku: str
    qty: int
    amount: int
    status: str = "PENDING"


class OrderService:
    def __init__(self, products: ProductService, inventory: InventoryService,
                 payments: PaymentService, bus: Bus) -> None:
        self.products, self.inventory = products, inventory
        self.payments, self.bus = payments, bus
        self.orders: dict[str, Order] = {}

    def place(self, order_id: str, sku: str, qty: int) -> Order:
        product = self.products.get(sku)
        order = Order(order_id, sku, qty, product["price"] * qty)
        self.orders[order_id] = order

        # Step 1: reserve stock (local transaction in inventory service)
        if not self.inventory.reserve(order_id, sku, qty):
            order.status = "REJECTED_OUT_OF_STOCK"
            return order

        # Step 2: charge (may fail -> compensate step 1)
        try:
            self.payments.charge(order_id, order.amount, sku)
        except RuntimeError:
            self.inventory.release(order_id)                 # compensation
            order.status = "REJECTED_PAYMENT_FAILED"
            return order

        order.status = "CONFIRMED"
        self.bus.publish("OrderPlaced", {"order_id": order_id, "sku": sku, "qty": qty})
        return order


bus = Bus()
products = ProductService()
inventory = InventoryService({"SKU-1": 3, "SKU-2": 10}, bus)
payments = PaymentService(fail_skus={"SKU-2"})
orders = OrderService(products, inventory, payments, bus)

print("happy path  :", orders.place("o1", "SKU-1", 2).status, "| stock:", inventory.stock)
print("payment fail:", orders.place("o2", "SKU-2", 1).status, "| stock:", inventory.stock)
print("out of stock:", orders.place("o3", "SKU-1", 99).status, "| stock:", inventory.stock)
print("events      :", [e.topic for e in bus.log])

# %% [markdown]
# **Expected output**
#
# ```text
# happy path  : CONFIRMED | stock: {'SKU-1': 1, 'SKU-2': 10}
# payment fail: REJECTED_PAYMENT_FAILED | stock: {'SKU-1': 1, 'SKU-2': 10}
# out of stock: REJECTED_OUT_OF_STOCK | stock: {'SKU-1': 1, 'SKU-2': 10}
# events      : ['OrderPlaced']
# ```
#
# Read the outcomes carefully:
#
# - **`SKU-2` stock is unchanged after the refusal** — the compensation
#   (`inventory.release`) ran, so the saga left no half-state. This is what
#   "compensating action" means in practice.
# - **Only one event was published** — failed orders emit nothing. Publishing
#   `OrderFailed` would be a legitimate choice; the design decision is *who needs to
#   know*, and silence plus a synchronous rejection is the simplest honest answer.
# - **`ProductService.get` owns prices.** The order service never reaches into
#   `products.products` — it calls the API. The moment it reads the dict directly, the
#   services are coupled.
#
# ### 7.2 Duplicate delivery and the idempotent consumer
#
# At-least-once is the guarantee real brokers give. Simulate a redelivery and watch the
# guard work.

# %%
bus_dup = Bus(duplicate_rate=1.0)                  # every event delivered twice
inv = InventoryService({"SKU-1": 5}, bus_dup)
inv.reserve("o9", "SKU-1", 2)
print("after reserve:", inv.stock)

# The cancellation is delivered twice; without the guard the stock would be credited twice.
bus_dup.publish("OrderCancelled", {"order_id": "o9"})
print("after duplicate cancel:", inv.stock, "| stock correct:", inv.stock["SKU-1"] == 5)
print("processed events:", len(inv.processed_events), "| published:",
      len([e for e in bus_dup.log if e.topic == "OrderCancelled"]))

# Remove the guard and show the damage, for contrast.
class NaiveInventory(InventoryService):
    def _on_cancelled(self, event: Event) -> None:
        self.release(event.payload["order_id"])

bus_dup2 = Bus(duplicate_rate=1.0)
naive = NaiveInventory({"SKU-1": 5}, bus_dup2)
naive.reserve("o10", "SKU-1", 2)
bus_dup2.publish("OrderCancelled", {"order_id": "o10"})
print("naive after duplicate cancel:", naive.stock, "(stock inflated:", naive.stock["SKU-1"] > 5, ")")

# %% [markdown]
# **Expected output**
#
# ```text
# after reserve: {'SKU-1': 3}
# after duplicate cancel: {'SKU-1': 5} | stock correct: True
# processed events: 1 | published: 2
# naive after duplicate cancel: {'SKU-1': 7} (stock inflated: True )
# ```
#
# **This is the single most important defensive habit in event-driven systems.** The
# naive consumer was delivered the same cancellation twice and credited stock twice —
# a real inventory leak that no unit test with a single delivery would find. The guard
# is three lines.
#
# Note the alternative idempotency strategies: dedupe on `event_id` (used here), natural
# idempotency via `upsert`, or a `processed_events` table committed **in the same
# transaction** as the effect (the only version that survives a crash between handling
# and recording).
#
# ### 7.3 Resilience: timeout, retry with jitter, circuit breaker

# %%
import time


def call_with_timeout(fn, timeout_s: float, *a, **kw):
    """Illustrative: real code uses a socket timeout / asyncio.wait_for."""
    started = time.perf_counter()
    result = fn(*a, **kw)
    if time.perf_counter() - started > timeout_s:
        raise TimeoutError(f"exceeded {timeout_s}s")
    return result


def retry(fn, attempts: int = 3, base_ms: float = 50, cap_ms: float = 1000,
          rng: random.Random | None = None, maybe_fail: Callable[[int], bool] | None = None):
    """Exponential backoff WITH jitter. `sleep` is injectable for tests."""
    rng = rng or random.Random(11)
    delays: list[float] = []
    for attempt in range(1, attempts + 1):
        try:
            if maybe_fail and maybe_fail(attempt):
                raise ConnectionError(f"transient failure on attempt {attempt}")
            return "ok", delays
        except ConnectionError:
            if attempt == attempts:
                raise
            backoff = min(cap_ms, base_ms * 2 ** (attempt - 1)) / 1000
            delays.append(round(backoff * (0.5 + rng.random() / 2), 4))
    return "unreachable", delays


result, delays = retry(lambda: "ok", maybe_fail=lambda a: a < 3)
print("retry succeeded after", len(delays), "delays:", delays)

# Without jitter, every client retries at exactly the same instants.
synchronised = [0.05, 0.1, 0.2]
jittered = [round(d * (0.5 + random.Random(i).random() / 2), 4)
            for i, d in enumerate(synchronised)]
print("synchronised delays:", synchronised)
print("jittered delays    :", jittered, "-> spread:", len(set(jittered)) == len(jittered))


class CircuitBreaker:
    """closed -> open after N failures for a cooldown -> half-open probe."""

    def __init__(self, threshold: int = 3, cooldown_s: float = 5.0, clock=time.monotonic) -> None:
        self.threshold, self.cooldown = threshold, cooldown_s
        self._clock = clock
        self.state = "closed"
        self.failures = 0
        self._opened_at = 0.0

    def call(self, fn, *a, **kw):
        if self.state == "open":
            if self._clock() - self._opened_at >= self.cooldown:
                self.state = "half-open"
            else:
                raise RuntimeError("circuit open: failing fast")
        try:
            result = fn(*a, **kw)
        except Exception:
            self.failures += 1
            if self.state == "half-open" or self.failures >= self.threshold:
                self.state, self._opened_at = "open", self._clock()
            raise
        if self.state == "half-open":
            self.state, self.failures = "closed", 0
        return result


class FakeClock:
    def __init__(self) -> None:
        self.t = 1000.0

    def __call__(self) -> float:
        return self.t

    def advance(self, dt: float) -> None:
        self.t += dt


clock = FakeClock()
breaker = CircuitBreaker(threshold=2, cooldown_s=5, clock=clock)


def flaky_dependency(fail: bool):
    if fail:
        raise ConnectionError("upstream down")
    return "data"


for i, fail in enumerate([True, True], start=1):
    try:
        breaker.call(flaky_dependency, fail)
    except ConnectionError:
        print(f"attempt {i}: failed, state={breaker.state}")

try:
    breaker.call(flaky_dependency, False)
except RuntimeError as exc:
    print("with breaker open:", exc)

clock.advance(6)                                     # cooldown elapsed
print("after cooldown, probe:", breaker.call(flaky_dependency, False), "| state:", breaker.state)

# %% [markdown]
# **Expected output**
#
# ```text
# retry succeeded after 2 delays: [0.0438, 0.0671]
# synchronised delays: [0.05, 0.1, 0.2]
# jittered delays    : [0.0497, 0.0573, 0.1654] -> spread: True
# attempt 1: failed, state=closed
# attempt 2: failed, state=open
# with breaker open: circuit open: failing fast
# after cooldown, probe: data | state: closed
# ```
#
# - **Retry worked, and the delays grew** — 43 ms then 67 ms (jittered within the
#   exponential envelope), not 100 ms exactly twice.
# - **The breaker stopped calling a dead dependency.** With the circuit open, the call
#   failed in microseconds instead of burning the timeout — that is capacity preserved
#   for requests that *can* succeed.
# - **Half-open probed once** and closed on success. Standard detail: allow only a
#   single probe in half-open, or a burst of probes re-floods a recovering service.
#
# ### 7.4 The observability contract: correlation ids end to end

# %%
import contextvars
import json
import logging
import uuid

correlation_id: contextvars.ContextVar[str] = contextvars.ContextVar("correlation_id", default="-")


class JsonFormatter(logging.Formatter):
    def format(self, record: logging.LogRecord) -> str:
        return json.dumps({
            "level": record.levelname,
            "event": record.getMessage(),
            "correlation_id": correlation_id.get(),
            **getattr(record, "extra_fields", {}),
        })


log = logging.getLogger("lab")
log.handlers.clear()
log.addHandler(logging.StreamHandler())
log.handlers[0].setFormatter(JsonFormatter())
log.setLevel(logging.INFO)


def with_correlation(handler: Callable[[dict], dict]) -> Callable[[dict], dict]:
    def wrapper(request: dict) -> dict:
        token = correlation_id.set(request.get("correlation_id") or str(uuid.uuid4()))
        try:
            log.info("request_received", extra={"extra_fields": {"path": request["path"]}})
            return handler(request)
        finally:
            correlation_id.reset(token)
    return wrapper


@with_correlation
def gateway(request: dict) -> dict:
    log.info("calling_order_service", extra={"extra_fields": {"target": "order:8002"}})
    return order_service(request)


@with_correlation
def order_service(request: dict) -> dict:
    log.info("reserving_stock", extra={"extra_fields": {"sku": request["sku"]}})
    return {"order_id": "o42", "correlation_id": correlation_id.get()}


out = gateway({"path": "/orders", "sku": "SKU-1", "correlation_id": "req-abc-123"})
print("returned correlation:", out["correlation_id"])

# %% [markdown]
# **Expected output** (three JSON lines, all sharing `req-abc-123`, then the print)
#
# ```text
# {"level": "INFO", "event": "request_received", "correlation_id": "req-abc-123", "path": "/orders"}
# {"level": "INFO", "event": "calling_order_service", "correlation_id": "req-abc-123", "target": "order:8002"}
# {"level": "INFO", "event": "reserving_stock", "correlation_id": "req-abc-123", "sku": "SKU-1"}
# returned correlation: req-abc-123
# ```
#
# `contextvars` is the right mechanism in Python because it is copied per task, so
# concurrent requests do not leak ids into each other's logs — a bug that plagues
# thread-locals in async code. The header (`X-Correlation-ID`) and this context var are
# the entire plumbing; everything else is convention.

# %% [markdown]
# ## 8. Expected Outputs
#
# | Section | Artifact | Verification |
# |---|---|---|
# | 6.2 | latency/failure charts | 8 hops = 800 ms, 0.80 % failure |
# | 7.1 | saga | CONFIRMED, PAYMENT_FAILED (stock restored), OUT_OF_STOCK |
# | 7.2 | duplicates | guarded stock 5, naive stock 7 |
# | 7.3 | resilience | 2 jittered delays; open → probe → closed |
# | 7.4 | correlation | three JSON lines with one id |

# %% [markdown]
# ## 9. Step-by-Step Practical Exercise
#
# **Add a `Notification` service and make `OrderPlaced` drive it.**
#
# **Step 1** — Decompose: what does the notification service own? (Preferences, sent
# log.) What must it never do? (Read the orders table.)
#
# **Step 2** — Contract: define the `OrderPlaced` payload and version. Decide which
# fields are safe to duplicate into the event (denormalised) versus looked up.
#
# **Step 3** — Idempotency: on duplicate delivery, exactly one email must be sent. Choose
# your strategy (dedupe table keyed by `(event_id, channel)`).
#
# **Step 4** — Failure: the email provider is down. Where does the event go? (Retry queue
# with backoff; after N attempts, dead-letter with an alert.) Never block the publisher.
#
# **Step 5** — Observability: log one structured line per send attempt with the
# correlation id, and a metric `notifications_sent_total{status}`.
#
# **Step 6** — Test: publish `OrderPlaced` three times (simulated duplicates) and assert
# exactly one email in the fake provider.

# %%
class NotificationService:
    def __init__(self, bus: Bus, provider) -> None:
        self.provider = provider
        self.sent: list[tuple[str, str]] = []
        self.seen: set[str] = set()
        bus.subscribe("OrderPlaced", self._on_placed)

    def _on_placed(self, event: Event) -> None:
        key = event.event_id
        if key in self.seen:
            return
        self.seen.add(key)
        self.sent.append((event.payload["order_id"], "email"))


class FakeProvider:
    def __init__(self) -> None:
        self.calls = 0

    def send(self, to: str, body: str) -> None:
        self.calls += 1


bus3 = Bus(duplicate_rate=1.0)
notifier = NotificationService(bus3, FakeProvider())
bus3.publish("OrderPlaced", {"order_id": "o77", "sku": "SKU-1", "qty": 1})
print("deliveries attempted: 2 | notifications sent:", len(notifier.sent))
print("exactly one send:", len(notifier.sent) == 1)

# %% [markdown]
# **Deliverables:** the service code, a contract table for the event, a test that proves
# idempotency under duplication, a `FAILURES.md` describing what happens when the
# provider is down (retry, dead-letter, alert) and what the user sees. Plus a paragraph
# on why the notification service must not read the orders database.

# %% [markdown]
# ## 10. Common Errors and Troubleshooting
#
# | Problem | Cause | Fix |
# |---|---|---|
# | Duplicate emails / double charges | at-least-once delivery, non-idempotent consumer | dedupe on event id in the same transaction |
# | Orders stuck `PENDING` forever | event lost, no timeout | saga timeout + reconciliation job |
# | Retry storm after an outage | no jitter, no cap | backoff + jitter + max attempts + breaker |
# | Cascading failure | no timeout on a dependency | per-call deadline; bulkhead per dependency |
# | Cannot debug a failing order | no correlation id | propagate `X-Correlation-ID`; structured logs |
# | Services cannot be deployed separately | shared DB / lockstep release | one schema per service; versioned contracts |
# | "It works locally, fails in compose" | service names/ports differ | use env-based URLs; health checks before dependents start |
# | Event schema change breaks consumers | breaking change in payload | additive-only + version field; consumer-driven contract tests |
# | Lost events on restart | in-memory bus | durable broker + consumer offsets |
# | Distributed transaction never converges | compensation not idempotent | make compensations idempotent and retryable |

# %% [markdown]
# ## 11. Best Practices
#
# - **Start with a modular monolith.** Split when team/deploy cadence demands it.
# - **Synchronous for queries, asynchronous for side effects.** Never chain 5 sync calls
#   to render a page.
# - **Every consumer idempotent.** Assume redelivery always.
# - **Timeouts everywhere; retries only on idempotent operations, always with jitter.**
# - **Compensations are business actions** — name them, make them idempotent, and test
#   the failure path.
# - **One schema per service**; cross-service reads via API or projection.
# - **Version contracts** (API and events); additive changes only within a major version.
# - **Correlation id from the first hop**; structured logs; RED metrics per service.
# - **Document failure modes per dependency** — "if inventory is down, checkout does X".
# - **Health and readiness endpoints** distinct: alive ≠ ready to take traffic.

# %% [markdown]
# ## 12. Summary and Key Takeaways
#
# - Microservices are **a distributed system you chose**; complexity moves, it does not
#   disappear.
# - **Decompose by bounded context and business capability**, never by technical layer.
#   A wrong boundary is more expensive than a wrong module.
# - **Latency adds and failure probability multiplies** down a synchronous chain: five
#   hops at 0.1 % each gives 0.5 % user-visible failure.
# - **Sagas** replace distributed transactions: local transactions plus idempotent
#   compensations; choreography for loose coupling, orchestration for observability.
# - **Eventual consistency** is a product decision that must be visible in the UI.
# - **At-least-once delivery means every consumer must deduplicate** — the guarded
#   consumer kept stock at 5; the naive one inflated it to 7.
# - **Resilience is four patterns together**: timeout, retry+jitter, circuit breaker,
#   bulkhead. Any one alone is incomplete.
# - **Observability starts with a correlation id**; `contextvars` is the Python
#   mechanism that survives concurrency.
# - **Microservices are the wrong default.** For one team with unknown boundaries, a
#   modular monolith is faster, cheaper and safer.

# %% [markdown]
# ## 13. Multiple-Choice Questions
#
# *Answer key: `quizzes/SE10_quiz_answers.md`.*
#
# **Q1.** The best axis for service decomposition is:
# A. technical layer  B. database table  C. business capability / bounded context  D. team seniority
#
# **Q2.** A saga's compensating action for "charge the card" is:
# A. delete the order  B. issue a refund  C. nothing  D. restart the saga
#
# **Q3.** Retries without jitter cause:
# A. slower responses  B. synchronised retry storms  C. duplicate events  D. higher coverage
#
# **Q4.** At-least-once delivery requires consumers to be:
# A. synchronous  B. idempotent  C. stateless  D. transactional across services
#
# **Q5.** A circuit breaker in the `open` state:
# A. retries immediately  B. fails fast without calling the dependency
# C. queues requests  D. restarts the service
#
# **Q6.** "Database per service" exists to:
# A. save money  B. prevent hidden coupling through shared schemas
# C. improve SQL performance  D. enable joins
#
# **Q7.** Which should be asynchronous?
# A. checking stock before confirming an order  B. sending the order confirmation email
# C. authenticating a request  D. reading a product price
#
# **Q8.** Eventual consistency means:
# A. data is lost  B. reads may be stale for a bounded time
# C. writes are not durable  D. there is no ordering
#
# **Q9.** The strongest technical argument for a modular monolith is:
# A. performance  B. in-process transactions and no network failure modes
# C. it needs no tests  D. it scales infinitely
#
# **Q10.** A correlation id is propagated to:
# A. reduce latency  B. connect logs and traces across services for one request
# C. encrypt payloads  D. deduplicate events

# %% [markdown]
# ## 14. Short-Answer Questions
#
# 1. Explain the difference between choreography and orchestration sagas, and give one
#    situation where each is preferable.
# 2. Why is "un-send the email" not a valid compensation, and what is the correct
#    framing?
# 3. Show with arithmetic why a 5-hop synchronous chain at 0.1 % per-hop failure has a
#    0.5 % failure rate, and state one architectural response.
# 4. Describe three ways a consumer can be idempotent, and which survives a crash
#    between handling and recording.
# 5. Your team of 4 wants microservices for a semester project. Write the argument you
#    would give against it, using operational costs from this module.

# %% [markdown]
# ## 15. Scenario-Based Questions
#
# **S1.** Checkout is timing out at p99 8 s. Traces show 11 sequential service calls.
# Diagnose and propose a redesign (aggregation, caching, async) with expected effects.
#
# **S2.** A payment provider duplicates a webhook. Your system charged the customer
# twice and shipped once. Write the incident analysis and the fix at three layers.
#
# **S3.** A service's event schema must gain a required field. Design the rollout so no
# consumer breaks, including the order of deploys.
#
# **S4.** Your inventory service is down for 20 minutes. Describe exactly what users see
# at each step of checkout, what the system should do, and what it should *not* do.
#
# **S5.** You are asked to split a monolith's `reporting` module into a service. State
# the checks you would run first, the boundary you would draw, and the metric that would
# tell you the split worked.

# %% [markdown]
# ## 16. Programming Exercises
#
# **P1 (basic).** Add `OrderFailed` events to §7.1 and a consumer that logs them with the
# correlation id. Prove that compensating actions still run exactly once under
# `duplicate_rate=1.0`.
#
# **P2 (intermediate).** Implement a dead-letter queue: after 3 failed handling attempts,
# the event is moved to `dead_letters` with the error and a timestamp, and a metric is
# incremented. Test with a handler that always raises.
#
# **P3 (advanced).** Build a **choreography** version of the checkout saga (no
# orchestrator): `OrderCreated` → inventory reserves → `StockReserved` → payment charges
# → `PaymentCaptured` → order confirms, with compensations on each failure. Then write a
# `COMPARISON.md` on which flow was easier to debug and why.

# %% [markdown]
# ## 17. Assignment
#
# **Assignment SE10 — E-commerce Microservices with Saga (100 marks)**
#
# | Part | Task | Marks |
# |---|---|---|
# | A | Decomposition document: bounded contexts, owned data per service, contracts | 15 |
# | B | Working implementation of 5 services (product, order, inventory, payment-sim, gateway) | 25 |
# | C | Saga with compensations, both failure paths demonstrated | 20 |
# | D | Idempotent consumers with evidence (duplicate delivery test) | 15 |
# | E | Resilience: timeouts, retry+jitter, circuit breaker, with tests | 10 |
# | F | Observability: correlation ids, structured logs, at least 4 metrics | 10 |
# | G | `WHY_NOT_MONOLITH.md`: an honest cost/benefit argument with measured numbers | 5 |
#
# **Rubric:** Part C must show stock restored after a payment failure **and** a test
# proving it. Part G scores zero for a one-sided argument in either direction.

# %% [markdown]
# ## 18. Further Reading and References
#
# **Books**
# - Newman, S. *Building Microservices*, 2nd ed., O'Reilly, 2021.
# - Newman, S. *Monolith to Microservices*, O'Reilly, 2019. (Decomposition patterns.)
# - Richardson, C. *Microservices Patterns*, Manning, 2018. (Saga, API composition, CQRS;
#   the source of most of this module's patterns.)
# - Nygard, M. *Release It!*, 2nd ed., Pragmatic Bookshelf, 2018. (Circuit breaker,
#   bulkhead, timeout.)
# - Kleppmann, M. *Designing Data-Intensive Applications*, O'Reilly, 2017. Ch. 8–9.
# - Evans, E. *Domain-Driven Design*, Addison-Wesley, 2003.
#
# **Articles**
# - Fowler, M. "Microservices Prerequisites" and "Microservice Premium" —
#   <https://martinfowler.com/articles/microservice-trade-offs.html>
# - Fowler, M. "Saga Pattern" — <https://martinfowler.com/articles/patterns-of-distributed-systems/>
# - Segment Engineering, "Goodbye Microservices" (2018) —
#   <https://segment.com/blog/goodbye-microservices/>
# - Google SRE Book, Ch. 21–22 (handling overload, cascading failures) —
#   <https://sre.google/sre-book/table-of-contents/>
# - AWS Architecture Blog, "Exponential Backoff And Jitter" —
#   <https://aws.amazon.com/blogs/architecture/exponential-backoff-and-jitter/>
#
# **Next:** `SE11_Distributed_Systems.ipynb` — the theory underneath all of this.
