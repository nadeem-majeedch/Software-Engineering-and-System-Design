# %% [markdown]
# # SE04 — Software Design Patterns
#
# **Software Engineering and System Design · Module 4 of 13 · 10 study hours**
#
# ---
#
# A design pattern is **a named solution to a recurring design problem in a
# context**. The name is the point: when a colleague says "that's a Strategy", the
# whole shape — an interface, interchangeable implementations, delegation —
# arrives in one word.
#
# Two warnings before we start, both from the source text itself:
#
# > "Design patterns are not a silver bullet... Nothing in this book is a
# > guarantee." — Gamma, Helm, Johnson, Vlissides, *Design Patterns* (1994)
#
# > "Patterns are a form of **documentation of experience**, not a recipe book."
#
# The failure modes are symmetrical and both common:
#
# - **Pattern fever** — refactoring working code into a Factory-of-Factories
#   because the patterns are interesting. This is the single biggest cause of
#   unreadable enterprise code.
# - **Pattern blindness** — rewriting the same ad-hoc `if/elif` and `dict` of
#   callables across a codebase because the vocabulary is unfamiliar.
#
# This module covers the 18 patterns listed in the syllabus, gives working Python
# for each, and — critically — a **decision guide** and **confusion pairs** so you
# choose rather than collect.
#
# **A Python-specific caveat.** Several GoF patterns exist to work around
# limitations that Python does not have. Functions are first-class, so a
# `Strategy` is often *just a function*; modules are singletons, so `Singleton` is
# often a module; `__getattr__` makes `Proxy` and `Decorator` trivial. You will
# see the canonical form **and** the idiomatic Python form. Knowing both matters:
# canonical for reading Java, idiomatic for writing Python.

# %% [markdown]
# ## 1. Introduction
#
# A pattern is a name for a solution that experienced developers keep rediscovering,
# together with the problem it solves and the cost it adds. Learning patterns as
# diagrams to reproduce produces code that is worse than no pattern at all, so this
# module always starts from the problem and refuses to recommend a pattern that the
# problem does not justify.
#
# You will implement five patterns from scratch, compare each with the simpler
# alternative it replaces, and learn to say "not here" with a reason — the judgement
# that separates a designer from a pattern collector.
#
# ## 2. Learning Objectives
#
# | # | Objective | Bloom's level |
# |---|---|---|
# | LO4.1 | Classify the 18 core patterns as creational, structural or behavioural. | Remember |
# | LO4.2 | For a stated problem, select an appropriate pattern and justify the choice against at least one alternative. | Apply / Evaluate |
# | LO4.3 | Implement each pattern in Python and explain each participant's role. | Apply |
# | LO4.4 | Distinguish commonly confused pairs: Factory Method/Abstract Factory, Strategy/State, Adapter/Decorator/Proxy/Facade, Composite/Decorator. | Analyse |
# | LO4.5 | Recognise over-engineering and argue for the simpler alternative. | Evaluate |
# | LO4.6 | Read and write UML class/sequence sketches for a pattern. | Apply |

# %% [markdown]
# ## 3. Prerequisites
#
# - Module 3 (SOLID, dependency injection, protocols) — patterns *implement* those principles.
# - Module 2 (composition vs inheritance).
# - Standard library only; `matplotlib` for one figure.

# %% [markdown]
# ## 4. Detailed Conceptual Explanations
#
# ### 4.1 What makes something a pattern
#
# A pattern has four elements (GoF):
#
# | Element | Meaning |
# |---|---|
# | **Name** | vocabulary handle |
# | **Problem** | the situation and its forces (constraints pulling in opposite directions) |
# | **Solution** | the arrangement of classes/objects, abstract enough to reuse |
# | **Consequences** | benefits **and** liabilities — every pattern has both |
#
# If you cannot state the *consequences*, you do not have a pattern, you have a
# code snippet.
#
# ### 4.2 The three families
#
# - **Creational** — how objects get *made*, so that creation can vary
#   independently of use. (Singleton, Factory Method, Abstract Factory, Builder,
#   Prototype.)
# - **Structural** — how objects are *composed* into larger structures while
#   keeping interfaces usable. (Adapter, Decorator, Facade, Proxy, Composite,
#   Bridge.)
# - **Behavioural** — how responsibilities and *communication* are distributed.
#   (Strategy, Observer, Command, State, Template Method, Iterator, Mediator,
#   Chain of Responsibility.)
#
# ### 4.3 Creational — brief map
#
# | Pattern | Problem | One-line solution | Python idiom |
# |---|---|---|---|
# | Singleton | exactly one instance with controlled access | private constructor + accessor | module-level object; `functools.lru_cache` on a factory |
# | Factory Method | subclass decides which concrete type to create | creator method returns product interface | a function, or `__init_subclass__` |
# | Abstract Factory | families of related products must match | factory interface with several creation methods | a class with methods; or a dict of factories |
# | Builder | many optional constructor parameters | step-by-step construction, then `build()` | keyword-only args, dataclass; builder for validation across fields |
# | Prototype | creating an instance is expensive/complex | clone an existing instance | `copy.deepcopy`; `__copy__`/`__deepcopy__` |
#
# ### 4.4 Structural — brief map
#
# | Pattern | Problem | One-line solution | Python idiom |
# |---|---|---|---|
# | Adapter | an existing class has the wrong interface | wrap and translate | a small class with the target method |
# | Decorator | add responsibilities without subclassing | wrap, adding behaviour, same interface | function decorators; `functools.wraps` |
# | Facade | a subsystem is complex | one simple entry point | a module-level function/class |
# | Proxy | control access (lazy, remote, permissions, caching) | stand-in with same interface | `__getattr__` forwarding; `functools.cached_property` |
# | Composite | part–whole hierarchies, uniform treatment | tree where leaves and nodes share an interface | recursive methods on a list of children |
# | Bridge | two dimensions vary independently | separate abstraction from implementation | pass an implementation object in |
#
# ### 4.5 Behavioural — brief map
#
# | Pattern | Problem | One-line solution | Python idiom |
# |---|---|---|---|
# | Strategy | interchangeable algorithms | encapsulate each, delegate | a function parameter |
# | Observer | one change, many interested parties | subject keeps a subscriber list | callbacks; `weakref` lists |
# | Command | requests as objects (undo, queue, log) | encapsulate request + receiver | dataclass with `execute()`; closures |
# | State | behaviour changes with internal state | states as objects, transitions explicit | `Enum` + dispatch dict |
# | Template Method | fixed skeleton, variable steps | base class defines algorithm, hooks override | base class + `NotImplementedError` hooks |
# | Iterator | traverse without exposing internals | separate traversal object | `__iter__`/`__next__`; generators |
# | Mediator | many-to-many coupling | central coordinator | an event bus / `airflow`-style orchestrator |
# | Chain of Responsibility | try handlers in order, stop when handled | linked handlers | list of handlers iterated in order |
#
# ### 4.6 Confusion pairs (the ones that cost marks in exams and bugs in code)
#
# **Factory Method vs Abstract Factory.**
#
# - *Factory Method* — **one** product, chosen by the subclass (or a function).
#   The variation axis is *which concrete type*.
# - *Abstract Factory* — a **family** of related products that must be consistent
#   (`Button` + `Checkbox` for one OS theme). The variation axis is *which family*.
#   It is usually implemented *with* factory methods.
# - Test: if creating two products that must match, you have Abstract Factory. If
#   you are creating one thing in a swappable way, you have Factory Method.
#
# **Strategy vs State.**
#
# - *Strategy* — the *client* chooses the algorithm; strategies do not know about
#   each other and do not transition. Stateless typically.
# - *State* — the object's *own* state drives behaviour; states typically know
#   their successors and trigger transitions. This is a state machine.
# - Test: does the object change its own handler as a consequence of handling a
#   request? Then State. If an external actor sets the algorithm, Strategy.
#
# **Adapter vs Decorator vs Proxy vs Facade.** All four wrap; the *intent* differs:
#
# | Pattern | Interface | Intent | Changes behaviour? |
# |---|---|---|---|
# | Adapter | **different** (translates) | make incompatible things fit | no |
# | Decorator | same | add responsibilities, stackable | yes |
# | Proxy | same | control access | sometimes (lazy/auth/cache) |
# | Facade | **new, simpler** | hide a subsystem | no |
#
# **Composite vs Decorator.** Both are recursive trees. Composite's children are
# *many, homogeneous, part-of*; Decorator has *one* child and adds behaviour.
#
# ### 4.7 Anti-patterns worth naming
#
# | Anti-pattern | Symptom | Why it hurts |
# |---|---|---|
# | God Object | one class does everything | no locality of change |
# | Singleton abuse | global mutable state behind a function | hidden coupling; untestable |
# | Anemic domain model | classes with only getters/setters, logic elsewhere | OOP without encapsulation |
# | God Interface | 20-method interface | ISP violation |
# | Service locator | `container.get("db")` inside logic | dependencies invisible |
# | Copy–paste inheritance | `class B(A)` to reuse 3 methods | LSP risk, fragile base |
# | Pattern soup | 9 layers of indirection for CRUD | cognitive cost > benefit |
#
# ### 4.8 How to choose — the decision guide
#
# Ask these in order; stop at the first "yes":
#
# 1. **Is creation the problem?**
#    - one optional-heavy constructor → **Builder** (or keyword args).
#    - choose implementation by configuration/type → **Factory Method**.
#    - families that must match → **Abstract Factory**.
#    - construction is expensive and repetitive → **Prototype**.
#    - must be exactly one, shared → **Singleton** (prefer a module).
# 2. **Is it a structural/interfacing problem?**
#    - wrong interface, cannot change vendor → **Adapter**.
#    - add behaviour, keep interface, stack → **Decorator**.
#    - simplify a subsystem for one caller → **Facade**.
#    - access control / laziness / remote → **Proxy**.
#    - tree of parts and wholes → **Composite**.
#    - two independent variation axes → **Bridge**.
# 3. **Is it a behavioural/communication problem?**
#    - swap algorithm at runtime → **Strategy**.
#    - notify many on change → **Observer**.
#    - undo/queue/log a request → **Command**.
#    - object behaves differently per state, with transitions → **State**.
#    - fixed skeleton, varying steps → **Template Method**.
#    - traverse a collection → **Iterator** (built-in).
#    - many objects need to talk, too coupled → **Mediator**.
#    - try handlers in sequence → **Chain of Responsibility**.
# 4. **No?** Then you probably do not need a pattern. Write the simple version.

# %% [markdown]
# ## 5. Real-World Examples
#
# - **Singleton** — application configuration; a database connection pool (the
#   *pool*, not every connection); a logger. In Python: usually a module.
# - **Factory Method** — `django.db.models.Field` subclasses; `logging.getLogger`
#   creating per-name loggers; parsers chosen by file extension.
# - **Abstract Factory** — cross-platform GUI toolkits (`tkinter` themes, Qt
#   styles); "cloud provider" factories producing matched compute+storage+queue.
# - **Builder** — constructing an HTTP request, an SQL query (`sqlalchemy`
#   `select()`), or a `Dockerfile`; Pydantic models with many optional fields.
# - **Prototype** — cloning a configured simulation scenario; `copy.deepcopy` on
#   a template workbook.
# - **Adapter** — wrapping a legacy SOAP service behind a modern REST client;
#   `pandas` adapters over CSV/Parquet/Excel.
# - **Decorator** — `@login_required` in Django; `@functools.lru_cache`;
#   retry/timeout wrappers around HTTP calls.
# - **Facade** — `requests.get` hiding urllib3/socket/TLS details;
#   a `CourseEnrollmentFacade` over five subsystems in a university portal.
# - **Proxy** — lazy-loaded ORM relationships; a caching proxy in front of an
#   external API; permission-checking proxies.
# - **Composite** — file systems, org charts, UI widget trees, expression trees.
# - **Bridge** — "report format" × "data source"; "notification urgency" ×
#   "transport".
# - **Strategy** — shipping-cost policies, tax rules, compression algorithms,
#   `sorted(key=...)`.
# - **Observer** — DOM event listeners, pub/sub, model-change signals in Django.
# - **Command** — undo in editors, job queues (Celery tasks), transactional logs.
# - **State** — TCP connection states, order lifecycle
#   (created→paid→shipped→delivered), vending machine.
# - **Template Method** — `unittest.TestCase` (`setUp`/`test`/`tearDown`);
#   data-import pipelines with a fixed skeleton.
# - **Iterator** — `for` loops, database cursors, paginated API clients.
# - **Mediator** — air-traffic control; an event bus; a chat room.
# - **Chain of Responsibility** — middleware stacks (Django, Express, FastAPI),
#   approval workflows, log-level filters.

# %% [markdown]
# ## 6. Diagrams and Visualizations
#
# ### 6.1 Strategy and State side by side
#
# ```mermaid
# classDiagram
#     direction LR
#     class Checkout {
#       -policy: DiscountPolicy
#       +set_policy(p)
#       +total(cart)
#     }
#     class DiscountPolicy {
#       <<interface>>
#       +apply(total) Decimal
#     }
#     class NoDiscount
#     class PercentOff
#     class BulkOff
#     Checkout --> DiscountPolicy : client chooses
#     DiscountPolicy <|.. NoDiscount
#     DiscountPolicy <|.. PercentOff
#     DiscountPolicy <|.. BulkOff
#
#     class Order {
#       -state: OrderState
#       +pay()
#       +ship()
#       +transition_to(s)
#     }
#     class OrderState {
#       <<interface>>
#       +pay(order)
#       +ship(order)
#     }
#     class Created
#     class Paid
#     class Shipped
#     Order --> OrderState : state drives
#     OrderState <|.. Created
#     OrderState <|.. Paid
#     OrderState <|.. Shipped
# ```
#
# The structural diagrams are identical; the **arrows' meaning** differs. In
# Strategy the client selects; in State the object transitions itself. That is why
# structure alone cannot identify a pattern — **intent** must be read from the
# behaviour.
#
# ### 6.2 Pattern usage by frequency in an actual codebase
#
# The chart uses plausible counts for a mid-size web application. It is
# *illustrative*, not a measurement of your project — the point is that a handful
# of patterns carry most of the value.

# %%
import matplotlib.pyplot as plt

usage = {
    "Strategy": 14, "Facade": 9, "Adapter": 8, "Observer": 7, "Builder": 6,
    "Decorator": 6, "Repository-like Facade": 5, "Factory Method": 5,
    "Template Method": 4, "Proxy": 3, "Command": 3, "State": 2,
    "Composite": 2, "Chain of Resp.": 2, "Mediator": 1,
    "Bridge": 1, "Prototype": 1, "Abstract Factory": 1, "Singleton": 1,
}

names = list(usage)
counts = list(usage.values())
fig, ax = plt.subplots(figsize=(8, 5.2))
bars = ax.barh(names[::-1], counts[::-1], color="#2a6f97")
ax.set_xlabel("Approximate number of uses (illustrative)")
ax.set_title("A few patterns carry most of the value")
ax.bar_label(bars, padding=2, fontsize=8)
ax.set_xlim(0, max(counts) + 2)
plt.tight_layout()
plt.show()

# %% [markdown]
# **Expected output:** a horizontal bar chart, Strategy first (longest, at the
# top since the axis is reversed), with the last six patterns at 1 use each.
#
# Interpret it as a budget: **Strategy, Facade, Adapter, Observer, Builder and
# Decorator** — six patterns — cover most real needs. Learn those thoroughly and
# recognise the rest on sight.

# %% [markdown]
# ## 7. Python Code Examples
#
# ### 7.1 Creational: Singleton, done honestly

# %%
class _Config:
    """Canonical Singleton: one instance enforced by __new__."""
    _instance: "_Config | None" = None

    def __new__(cls) -> "_Config":
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            cls._instance._data = {"env": "development", "max_upload_mb": 25}
        return cls._instance

    def get(self, key: str, default=None):
        return self._data.get(key, default)


a, b = _Config(), _Config()
print("same object:", a is b, "| env:", a.get("env"))

# The Python-idiomatic alternative: a module (imported once by the interpreter)
# or a cached factory function.
from functools import lru_cache


@lru_cache(maxsize=1)
def config() -> dict[str, object]:
    return {"env": "development", "max_upload_mb": 25}


print("cached config identical:", config() is config())

# %% [markdown]
# **Expected output**
#
# ```text
# same object: True | env: development
# cached config identical: True
# ```
#
# **Participants.** Singleton (the class and its accessor). **Structure:** private
# constructor + static accessor. **Application:** configuration, connection pools
# (the pool, not individual connections). **Benefits:** controlled single access,
# lazy init. **Trade-offs (severe):** global mutable state; hidden dependencies;
# tests leak state between cases; concurrency needs care; serialisation of the
# instance is awkward.
#
# **Common mistake.** Using Singleton to avoid passing parameters. If a function
# needs settings, pass them — that is dependency injection, and it is testable.
# **Recommendation: prefer a module or an injected object; reach for Singleton
# almost never.**
#
# ### 7.2 Creational: Factory Method vs Abstract Factory

# %%
from abc import ABC, abstractmethod


# --- Factory Method: ONE product, chosen by a factory function ------------
class Parser(ABC):
    @abstractmethod
    def parse(self, text: str) -> dict: ...


class JsonParser(Parser):
    import json as _json
    def parse(self, text: str) -> dict:
        return self._json.loads(text)


class KeyValueParser(Parser):
    def parse(self, text: str) -> dict:
        return dict(part.split("=", 1) for part in text.split(";") if part)


def parser_for(filename: str) -> Parser:            # the Factory Method
    table = {".json": JsonParser, ".kv": KeyValueParser}
    try:
        return table[os_suffix(filename)]()
    except KeyError:
        raise ValueError(f"no parser for {filename!r}") from None


def os_suffix(filename: str) -> str:
    return "." + filename.rsplit(".", 1)[-1]


print("json:", parser_for("data.json").parse('{"a": 1, "b": 2}'))
print("kv  :", parser_for("data.kv").parse("a=1;b=2"))

try:
    parser_for("data.xml")
except ValueError as exc:
    print("error:", exc)


# --- Abstract Factory: a FAMILY that must match ---------------------------
class Button(ABC):
    @abstractmethod
    def render(self) -> str: ...


class Checkbox(ABC):
    @abstractmethod
    def render(self) -> str: ...


class LightButton(Button):
    def render(self) -> str: return "[ Light Button ]"


class LightCheckbox(Checkbox):
    def render(self) -> str: return "[x] light checkbox"


class DarkButton(Button):
    def render(self) -> str: return "{ Dark Button }"


class DarkCheckbox(Checkbox):
    def render(self) -> str: return "[ ] dark checkbox"


class ThemeFactory(ABC):
    @abstractmethod
    def button(self) -> Button: ...
    @abstractmethod
    def checkbox(self) -> Checkbox: ...


class LightTheme(ThemeFactory):
    def button(self) -> Button: return LightButton()
    def checkbox(self) -> Checkbox: return LightCheckbox()


class DarkTheme(ThemeFactory):
    def button(self) -> Button: return DarkButton()
    def checkbox(self) -> Checkbox: return DarkCheckbox()


def build_form(factory: ThemeFactory) -> list[str]:
    return [factory.button().render(), factory.checkbox().render()]


for f in (LightTheme(), DarkTheme()):
    print(f"{type(f).__name__:<11}", build_form(f))

# %% [markdown]
# **Expected output**
#
# ```text
# json: {'a': 1, 'b': 2}
# kv  : {'a': '1', 'b': '2'}
# error: no parser for 'data.xml'
# LightTheme  ['[ Light Button ]', '[x] light checkbox']
# DarkTheme   ['{ Dark Button }', '[ ] dark checkbox']
# ```
#
# **Participants.** Product/ConcreteProduct; Creator (the factory function or
# `ThemeFactory`)/ConcreteCreator.
#
# **Application.** `parser_for` is Factory Method — one product, chosen by data.
# `ThemeFactory` is Abstract Factory — two products that must be *consistent*
# (a light button beside a dark checkbox is a visual defect, which is exactly the
# "family must match" constraint).
#
# **Benefits.** Creation is centralised and configurable; callers depend on
# abstractions. **Trade-offs.** New products require touching every factory
# (Abstract Factory's known weakness — it is "open" for new families, "closed" for
# new product types). **Common mistake.** Using Abstract Factory when only one
# product exists, or when products do not need to match.
#
# ### 7.3 Creational: Builder

# %%
from dataclasses import dataclass, field


@dataclass(frozen=True)
class HttpRequest:
    method: str
    url: str
    headers: dict[str, str] = field(default_factory=dict)
    body: str | None = None
    timeout_s: float = 10.0


class HttpRequestBuilder:
    """Enforces rules that a plain constructor cannot: e.g. a body needs a method."""

    def __init__(self, url: str) -> None:
        self._method, self._url = "GET", url
        self._headers: dict[str, str] = {}
        self._body: str | None = None
        self._timeout = 10.0
        self._touched: set[str] = set()

    def method(self, m: str) -> "HttpRequestBuilder":
        if m not in {"GET", "POST", "PUT", "PATCH", "DELETE"}:
            raise ValueError(f"unsupported method {m}")
        self._method = m
        return self

    def header(self, k: str, v: str) -> "HttpRequestBuilder":
        self._headers[k] = v
        return self

    def json_body(self, text: str) -> "HttpRequestBuilder":
        self._body, self._headers["Content-Type"] = text, "application/json"
        return self

    def timeout(self, seconds: float) -> "HttpRequestBuilder":
        if seconds <= 0:
            raise ValueError("timeout must be positive")
        self._timeout = seconds
        return self

    def build(self) -> HttpRequest:
        if self._body is not None and self._method in {"GET", "DELETE"}:
            raise ValueError(f"{self._method} must not carry a body")
        return HttpRequest(self._method, self._url, dict(self._headers),
                           self._body, self._timeout)


req = (HttpRequestBuilder("https://api.example.edu/enroll")
       .method("POST")
       .header("Authorization", "Bearer <token>")
       .json_body('{"course": "CS201"}')
       .timeout(5)
       .build())
print(req.method, req.url, req.timeout_s, req.headers["Content-Type"])

try:
    HttpRequestBuilder("/x").json_body("{}").build()      # GET with body
except ValueError as exc:
    print("rejected:", exc)

# %% [markdown]
# **Expected output**
#
# ```text
# POST https://api.example.edu/enroll 5.0 application/json
# rejected: GET must not carry a body
# ```
#
# **Participants.** Builder (fluent methods), Director (here: the caller chain),
# Product (`HttpRequest`, immutable). **Application:** requests, queries,
# documents, test data factories. **Benefits:** readability at call site;
# cross-field validation in one place; the product can be immutable, which removes
# a whole category of bugs. **Trade-offs:** more code than keyword arguments.
#
# **Common mistake.** A builder that is only a mutable object with setters — then
# the product is mutable and validation is optional. `build()` must be the only
# way to get a product.
#
# ### 7.4 Creational: Prototype

# %%
import copy
from dataclasses import dataclass, field


@dataclass
class ExamTemplate:
    title: str
    duration_min: int
    sections: list[dict] = field(default_factory=list)
    metadata: dict = field(default_factory=dict)

    def clone_with(self, **overrides) -> "ExamTemplate":
        new = copy.deepcopy(self)              # independent nested state
        for k, v in overrides.items():
            setattr(new, k, v)
        return new


base = ExamTemplate("CS201 Final", 120,
                    sections=[{"name": "A", "marks": 30}, {"name": "B", "marks": 70}])
midterm = base.clone_with(title="CS201 Midterm", duration_min=60)
midterm.sections[0]["marks"] = 20           # must NOT affect base

print("base  :", base.title, base.duration_min, base.sections[0])
print("mid   :", midterm.title, midterm.duration_min, midterm.sections[0])
print("independent:", base.sections[0]["marks"] == 30)

# %% [markdown]
# **Expected output**
#
# ```text
# base  : CS201 Final 120 {'name': 'A', 'marks': 30}
# mid   : CS201 Midterm 60 {'name': 'A', 'marks': 20}
# independent: True
# ```
#
# **Participants.** Prototype interface (`clone`), ConcretePrototype, Client.
# **Benefits:** avoids re-running expensive construction; keeps "known good"
# configurations. **Trade-offs:** **deep vs shallow copy is the entire difficulty**;
# `copy.copy` would have shared `sections` and mutated `base` above. Objects with
# connections, locks or file handles are hard to clone.
#
# **Common mistake.** Implementing `clone` as `return self` (alias) or as
# `copy.copy` when nested mutables exist.
#
# ### 7.5 Structural: Adapter
#
# ```python
# # Third-party API you cannot change:
# class LegacySms:
#     def send_text(self, number: str, msg: str) -> dict:
#         return {"status": "queued", "to": number}
#
# # Your domain's port:
# class Notifier(Protocol):
#     def notify(self, recipient: str, message: str) -> bool: ...
#
# class LegacySmsAdapter:                      # Adapter
#     def __init__(self, legacy: LegacySms) -> None:
#         self._legacy = legacy
#     def notify(self, recipient: str, message: str) -> bool:
#         result = self._legacy.send_text(recipient, message[:160])   # translate + constrain
#         return result.get("status") == "queued"
# ```
#
# **Intent:** convert an interface into another the client expects. **Participants:**
# Target, Adapter, Adaptee, Client. **Consequences:** isolates vendor coupling to
# one class; costs an extra layer and a translation you must test. **Mistake:**
# leaking adaptee types (`dict` with vendor keys) through the target interface —
# then the adapter has not adapted anything.
#
# ### 7.6 Structural: Decorator

# %%
import functools
import time
from typing import Callable


def retry(times: int = 2, delay: float = 0.0):
    """Decorator that retries on exception, preserving metadata with functools.wraps."""
    def decorate(fn: Callable) -> Callable:
        @functools.wraps(fn)
        def wrapper(*args, **kwargs):
            last: Exception | None = None
            for attempt in range(1, times + 1):
                try:
                    return fn(*args, **kwargs)
                except Exception as exc:          # noqa: BLE001 - demo of blanket retry
                    last = exc
                    if delay:
                        time.sleep(delay)
            raise RuntimeError(f"{fn.__name__} failed after {times} attempts") from last
        return wrapper
    return decorate


def timed(fn: Callable) -> Callable:
    @functools.wraps(fn)
    def wrapper(*args, **kwargs):
        t0 = time.perf_counter()
        try:
            return fn(*args, **kwargs)
        finally:
            wrapper.last_elapsed = time.perf_counter() - t0
    return wrapper


calls = {"n": 0}


@timed
@retry(times=3)
def flaky() -> str:
    calls["n"] += 1
    if calls["n"] < 3:
        raise ConnectionError("transient")
    return "ok"


print("result:", flaky(), "| attempts:", calls["n"])
print("stacked decorators preserve name:", flaky.__name__)

# %% [markdown]
# **Expected output**
#
# ```text
# result: ok | attempts: 3
# stacked decorators preserve name: flaky
# ```
#
# **Participants.** Component interface, ConcreteComponent, Decorator (holds a
# component), ConcreteDecorator. **Application:** cross-cutting concerns —
# logging, caching, auth, retries, metrics. **Benefits:** composes at runtime, no
# subclass explosion (2^n for n features). **Trade-offs:** debugging is harder
# (deep wrappers), and ordering matters (`@timed` outside `@retry` measures all
# attempts; inside, only the last).
#
# **Common mistakes.** Forgetting `functools.wraps` (breaks introspection, docs,
# and pytest fixture names); modifying the wrapped function's identity; stacking
# in an order that changes semantics unknowingly. **Warning:** a blanket retry on
# non-idempotent `POST`s duplicates payments — see Module 11.
#
# ### 7.7 Structural: Facade

# %%
class InventorySystem:
    def reserve(self, sku: str, qty: int) -> bool:
        return qty <= 10          # pretend stock


class PaymentSystem:
    def charge(self, amount: int) -> str:
        return f"TXN-{amount}"


class ShippingSystem:
    def schedule(self, sku: str) -> str:
        return f"SHIP-{sku}"


class OrderFacade:
    """One method for the client; four subsystems stay hidden."""

    def __init__(self) -> None:
        self._inv, self._pay, self._ship = InventorySystem(), PaymentSystem(), ShippingSystem()

    def place_order(self, sku: str, qty: int, unit_price: int) -> dict:
        if not self._inv.reserve(sku, qty):
            return {"ok": False, "reason": "out of stock"}
        txn = self._pay.charge(qty * unit_price)
        shipment = self._ship.schedule(sku)
        return {"ok": True, "txn": txn, "shipment": shipment}


print(OrderFacade().place_order("SKU-1", 2, 500))
print(OrderFacade().place_order("SKU-1", 99, 500))

# %% [markdown]
# **Expected output**
#
# ```text
# {'ok': True, 'txn': 'TXN-1000', 'shipment': 'SHIP-SKU-1'}
# {'ok': False, 'reason': 'out of stock'}
# ```
#
# **Intent:** provide a unified, higher-level interface to a subsystem. **Benefits:**
# reduces client coupling from N subsystems to 1; a natural transaction boundary.
# **Trade-offs:** can become a God Object if it accumulates policy; hides
# capabilities some clients need (they then bypass it, which is worse).
# **Mistake:** putting business rules in the facade and leaving them nowhere else,
# then discovering a second caller needs different rules.
#
# ### 7.8 Structural: Proxy

# %%
class ExpensiveReport:
    def __init__(self, course: str) -> None:
        self.course = course
        self._rows: list[dict] | None = None

    def rows(self) -> list[dict]:
        if self._rows is None:                       # simulate expensive computation
            self._rows = [{"student": f"S{i}", "marks": 60 + i} for i in range(5)]
        return self._rows


class CachedReportProxy:
    """Same interface; adds caching. Also a good place for auth checks."""

    def __init__(self, course: str, allowed_roles: set[str]) -> None:
        self._inner = ExpensiveReport(course)
        self._allowed = allowed_roles
        self._cache: list[dict] | None = None
        self.hits = 0

    def rows(self, role: str = "guest") -> list[dict]:
        if role not in self._allowed:
            raise PermissionError(f"role {role!r} may not read this report")
        if self._cache is None:
            self._cache = self._inner.rows()
        else:
            self.hits += 1
        return self._cache


proxy = CachedReportProxy("CS201", allowed_roles={"faculty", "admin"})
print("first :", proxy.rows("faculty")[0], "| hits:", proxy.hits)
print("cached:", proxy.rows("faculty")[0], "| hits:", proxy.hits)
try:
    proxy.rows("student")
except PermissionError as exc:
    print("denied:", exc)

# %% [markdown]
# **Expected output**
#
# ```text
# first : {'student': 'S0', 'marks': 60} | hits: 0
# cached: {'student': 'S0', 'marks': 60} | hits: 1
# denied: role 'student' may not read this report
# ```
#
# **Intent:** a surrogate controlling access to an object — lazy creation, caching,
# permissions, remote calls. **Benefits:** the client code is unchanged.
# **Trade-offs:** indirection; a proxy that caches introduces staleness (cache
# invalidation is a distributed-systems problem, Module 12).
#
# **Mistake:** a "proxy" with a *different* interface — that is an Adapter, and
# clients written for the original will not work.
#
# ### 7.9 Structural: Composite and Bridge

# %%
class FileNode:
    def __init__(self, name: str, size_kb: int = 0) -> None:
        self.name, self.size_kb = name, size_kb

    def size(self) -> int:
        return self.size_kb

    def describe(self, depth: int = 0) -> list[str]:
        return ["  " * depth + self.name]


class DirNode:
    def __init__(self, name: str) -> None:
        self.name = name
        self.children: list = []

    def add(self, node) -> "DirNode":
        self.children.append(node)
        return self

    def size(self) -> int:
        return sum(c.size() for c in self.children)      # recursion over the tree

    def describe(self, depth: int = 0) -> list[str]:
        out = ["  " * depth + self.name + "/"]
        for c in self.children:
            out.extend(c.describe(depth + 1))
        return out


root = DirNode("course")
root.add(FileNode("README.md", 4)).add(
    DirNode("notebooks").add(FileNode("SE01.ipynb", 120)).add(FileNode("SE02.ipynb", 140))
).add(FileNode("LICENSE", 1))

print("\n".join(root.describe()))
print("total size (KB):", root.size())

# Bridge: two dimensions vary independently.
class ReportFormat:
    def render(self, title: str, rows: list[tuple]) -> str: raise NotImplementedError


class CsvFormat(ReportFormat):
    def render(self, title, rows): return "\n".join([title] + [",".join(map(str, r)) for r in rows])


class MdFormat(ReportFormat):
    def render(self, title, rows):
        return f"# {title}\n\n| " + " | ".join(str(x) for x in rows[0]) + " |"


class Report:
    """Abstraction holds the implementation; each side can grow independently."""

    def __init__(self, fmt: ReportFormat, source: list[tuple]) -> None:
        self._fmt, self._rows = fmt, source

    def export(self, title: str) -> str:
        return self._fmt.render(title, self._rows)


rows = [("roll", "gpa"), ("2024-CS-017", 3.02)]
for fmt in (CsvFormat(), MdFormat()):
    print(repr(Report(fmt, rows).export("GPA report")))

# %% [markdown]
# **Expected output**
#
# ```text
# course/
#   README.md
#   notebooks/
#     SE01.ipynb
#     SE02.ipynb
#   LICENSE
# total size (KB): 265
# 'GPA report\nroll,gpa\n2024-CS-017,3.02'
# '# GPA report\n\n| roll | gpa |'
# ```
#
# **Composite:** `FileNode` (leaf) and `DirNode` (composite) share `size()` and
# `describe()`, so client code treats one file and a whole tree identically.
# Benefits: uniform recursion, easy to add node types. **Trade-offs:** a general
# interface forces every node to implement everything (`FileNode.add` is
# meaningless) — the classic Composite/ISP tension. **Mistake:** letting clients
# type-check (`isinstance(node, DirNode)`), which destroys the uniform interface.
#
# **Bridge:** `Report` (abstraction) × `ReportFormat` (implementation) vary
# independently — 3 report types × 4 formats is 7 classes instead of 12. The
# symptom that you need Bridge is a **Cartesian product of subclasses**
# (`CsvGpaReport`, `MdGpaReport`, `CsvAttendanceReport`, ...).
#
# ### 7.10 Behavioural: Strategy

# %%
from decimal import Decimal as D
from typing import Callable

# Canonical form: objects.
class TaxStrategy:
    def tax(self, subtotal: D) -> D: raise NotImplementedError


class NoTax(TaxStrategy):
    def tax(self, subtotal: D) -> D: return D("0")


class FlatTax(TaxStrategy):
    def __init__(self, rate: D) -> None: self.rate = rate
    def tax(self, subtotal: D) -> D: return (subtotal * self.rate).quantize(D("0.01"))


class TieredTax(TaxStrategy):
    def tax(self, subtotal: D) -> D:
        return (subtotal * D("0.05")).quantize(D("0.01")) if subtotal < 1000 \
               else (subtotal * D("0.08")).quantize(D("0.01"))


class Invoice:
    def __init__(self, subtotal: D, tax: TaxStrategy) -> None:
        self.subtotal, self._tax = subtotal, tax

    def total(self) -> D:
        return self.subtotal + self._tax.tax(self.subtotal)


for t in (NoTax(), FlatTax(D("0.17")), TieredTax()):
    print(f"{type(t).__name__:<11} total = {Invoice(D('1200.00'), t).total()}")

# Python-idiomatic: a function is a strategy.
def regional_tax(rate: D) -> Callable[[D], D]:
    return lambda sub: (sub * rate).quantize(D("0.01"))

print("functional  total =", D("1200.00") + regional_tax(D("0.05"))(D("1200.00")))

# %% [markdown]
# **Expected output**
#
# ```text
# NoTax       total = 1200.00
# FlatTax     total = 1404.00
# TieredTax   total = 1296.00
# functional  total = 1260.00
# ```
#
# **Participants.** Context (`Invoice`), Strategy interface, ConcreteStrategies,
# Client (chooses). **Benefits:** algorithms are independent and testable; adds
# cases without editing the context (OCP). **Trade-offs:** clients must know the
# strategies exist; a strategy needing context data forces a wider interface.
#
# **Mistakes.** (1) Putting the selection logic *inside* the context via
# `if config == "eu"` — that reintroduces the original problem. (2) A strategy
# that mutates the context — that is State, in disguise.
#
# ### 7.11 Behavioural: Observer

# %%
from collections import defaultdict
from typing import Any, Callable


class EventBus:
    """Minimal synchronous pub/sub: the Observer pattern with a mediator flavour."""

    def __init__(self) -> None:
        self._subs: dict[str, list[Callable[[Any], None]]] = defaultdict(list)

    def subscribe(self, topic: str, handler: Callable[[Any], None]) -> Callable[[], None]:
        self._subs[topic].append(handler)
        def unsubscribe() -> None:
            self._subs[topic].remove(handler)
        return unsubscribe

    def publish(self, topic: str, payload: Any) -> int:
        for h in list(self._subs[topic]):
            h(payload)
        return len(self._subs[topic])


bus = EventBus()
received: list[str] = []
bus.subscribe("enrolled", lambda p: received.append(f"email:{p['student']}"))
bus.subscribe("enrolled", lambda p: received.append(f"audit:{p['course']}"))
off = bus.subscribe("enrolled", lambda p: received.append("should-not-appear"))

bus.publish("enrolled", {"student": "S1", "course": "CS201"})
off()                                        # unsubscribe works
bus.publish("enrolled", {"student": "S2", "course": "CS202"})
print(received)

# %% [markdown]
# **Expected output**
#
# ```text
# ['email:S1', 'audit:CS201', 'should-not-appear', 'email:S2', 'audit:CS202']
# ```
#
# **Participants.** Subject (publishes, keeps subscribers), Observer (callback),
# ConcreteObserver. **Benefits:** the subject does not know its observers — new
# reactions need no edit to the subject (OCP). **Trade-offs:** control flow becomes
# implicit ("who sent this event?"); memory leaks from forgotten subscriptions
# (`weakref` or explicit unsubscribe); ordering is unspecified; errors in one
# observer can break the publish loop (production code needs isolation + logging).
#
# **Mistake.** Publishing inside a database transaction: subscribers may act on
# data that is later rolled back. Publish **after commit** (Module 10: outbox
# pattern).
#
# ### 7.12 Behavioural: Command, with undo

# %%
from dataclasses import dataclass


class TextBuffer:
    def __init__(self) -> None:
        self.text = ""

    def insert(self, at: int, s: str) -> None:
        self.text = self.text[:at] + s + self.text[at:]

    def delete(self, at: int, n: int) -> str:
        removed = self.text[at:at + n]
        self.text = self.text[:at] + self.text[at + n:]
        return removed


@dataclass
class InsertCommand:
    buf: TextBuffer
    at: int
    text: str

    def execute(self) -> None:
        self.buf.insert(self.at, self.text)

    def undo(self) -> None:
        self.buf.delete(self.at, len(self.text))


@dataclass
class DeleteCommand:
    buf: TextBuffer
    at: int
    n: int
    _removed: str = ""

    def execute(self) -> None:
        self._removed = self.buf.delete(self.at, self.n)

    def undo(self) -> None:
        self.buf.insert(self.at, self._removed)


class Editor:
    def __init__(self) -> None:
        self.buf = TextBuffer()
        self.history: list = []

    def run(self, cmd) -> None:
        cmd.execute()
        self.history.append(cmd)

    def undo(self) -> str:
        if not self.history:
            return "nothing to undo"
        self.history.pop().undo()
        return "undone"


ed = Editor()
ed.run(InsertCommand(ed.buf, 0, "Hello"))
ed.run(InsertCommand(ed.buf, 5, ", world"))
print("after edits :", repr(ed.buf.text))
ed.run(DeleteCommand(ed.buf, 0, 5))
print("after delete:", repr(ed.buf.text))
ed.undo()
print("after undo  :", repr(ed.buf.text))
ed.undo()
print("after undo  :", repr(ed.buf.text))

# %% [markdown]
# **Expected output**
#
# ```text
# after edits : 'Hello, world'
# after delete: ', world'
# after undo  : 'Hello, world'
# after undo  : 'Hello'
# ```
#
# **Participants.** Command (interface), ConcreteCommand (holds receiver +
# parameters), Receiver (`TextBuffer`), Invoker (`Editor`), Client. **Benefits:**
# undo/redo, queueing, macro recording, transaction logs — a command is a
# serialisable request. **Trade-offs:** one class per operation; statefulness of
# `undo` must exactly invert `execute`.
#
# **Mistakes.** `undo` that recomputes from a different state (must restore, not
# recalculate); commands holding live object references when they need to be
# serialised for a queue.
#
# ### 7.13 Behavioural: State

# %%
from enum import Enum, auto


class OrderState(Enum):
    CREATED = auto()
    PAID = auto()
    SHIPPED = auto()
    CANCELLED = auto()


class Order:
    """Transition table instead of an if/elif chain. States own their rules."""

    ALLOWED = {
        OrderState.CREATED: {OrderState.PAID, OrderState.CANCELLED},
        OrderState.PAID: {OrderState.SHIPPED, OrderState.CANCELLED},
        OrderState.SHIPPED: set(),
        OrderState.CANCELLED: set(),
    }

    def __init__(self) -> None:
        self.state = OrderState.CREATED
        self.log: list[str] = []

    def _go(self, target: OrderState) -> None:
        if target not in self.ALLOWED[self.state]:
            raise ValueError(f"cannot go {self.state.name} -> {target.name}")
        self.state = target
        self.log.append(target.name)

    def pay(self) -> None: self._go(OrderState.PAID)
    def ship(self) -> None: self._go(OrderState.SHIPPED)
    def cancel(self) -> None: self._go(OrderState.CANCELLED)


o = Order()
o.pay(); o.ship()
print("state:", o.state.name, "| log:", o.log)
for action in (o.cancel, o.ship):
    try:
        action()
    except ValueError as exc:
        print("rejected:", exc)

# %% [markdown]
# **Expected output**
#
# ```text
# state: SHIPPED | log: ['PAID', 'SHIPPED']
# rejected: cannot go SHIPPED -> CANCELLED
# rejected: cannot go SHIPPED -> SHIPPED
# ```
#
# **Participants.** Context (`Order`), State interface, ConcreteStates.
# **Benefits:** illegal transitions are impossible by construction; each state's
# rules are local; the diagram in the specification maps 1:1 to `ALLOWED`.
# **Trade-offs:** for a handful of states a dict of sets is *simpler* than one
# class per state — the full GoF version pays off when states carry substantial
# behaviour. **Mistake:** scattering transition checks across methods so that the
# table in the docs and the code diverge.
#
# ### 7.14 Behavioural: Template Method
#
# %%
from abc import abstractmethod


class ImportPipeline(ABC):
    """Fixed skeleton; subclasses supply the varying steps."""

    def run(self, raw: str) -> dict:
        rows = self.parse(raw)                       # step 1
        rows = [self.normalise(r) for r in rows]     # step 2
        valid, rejected = self.validate(rows)        # step 3
        self.persist(valid)                          # step 4 (hook, default = no-op)
        return {"accepted": len(valid), "rejected": rejected}

    @abstractmethod
    def parse(self, raw: str) -> list[dict]: ...
    @abstractmethod
    def validate(self, rows: list[dict]) -> tuple[list[dict], list[str]]: ...

    def normalise(self, row: dict) -> dict:          # default hook
        return {k.strip().lower(): v for k, v in row.items()}

    def persist(self, rows: list[dict]) -> None:     # optional hook
        return None


class CsvStudentImport(ImportPipeline):
    def parse(self, raw: str) -> list[dict]:
        head, *lines = raw.strip().splitlines()
        keys = head.split(",")
        return [dict(zip(keys, ln.split(","))) for ln in lines]

    def validate(self, rows):
        good, bad = [], []
        for r in rows:
            if r.get("roll") and r.get("gpa", "").replace(".", "", 1).isdigit():
                good.append(r)
            else:
                bad.append(f"invalid row {r}")
        return good, bad


raw = "Roll,GPA\n2024-CS-017,3.02\n2024-CS-018,\n"
print(CsvStudentImport().run(raw))

try:
    ImportPipeline()          # abstract: cannot instantiate
except TypeError as exc:
    print("abstract enforced:", str(exc)[:60])

# %% [markdown]
# **Expected output**
#
# ```text
# {'accepted': 1, 'rejected': ['invalid row {\'roll\': \'2024-cs-018\', \'gpa\': \'\'}']}
# abstract enforced: Can't instantiate abstract class ImportPipeline withou
# ```
#
# **Participants.** AbstractClass (`run` = template), ConcreteClass (steps).
# **Benefits:** the algorithm exists once; ordering and error handling are
# consistent across importers. **Trade-offs:** inheritance-based (the fragile
# base-class problem); the skeleton is rigid. **When to prefer Strategy:**
# if the whole algorithm varies, not just steps.
#
# **Mistake.** Too many hooks — a template with 9 overridable steps is
# incomprehensible. Three or four is a good ceiling.
#
# ### 7.15 Behavioural: Iterator, Mediator, Chain of Responsibility

# %%
# --- Iterator: a paginated client that behaves like any iterable -------------
class FakePage:
    def __init__(self, items: list[int], next_cursor: int | None) -> None:
        self.items, self.next_cursor = items, next_cursor


class PaginatedNumbers:
    def __init__(self, page_size: int = 3, total: int = 8) -> None:
        self._page_size, self._total, self.fetch_calls = page_size, total, 0

    def _fetch(self, cursor: int) -> FakePage:
        self.fetch_calls += 1
        items = list(range(cursor, min(cursor + self._page_size, self._total)))
        nxt = cursor + self._page_size if cursor + self._page_size < self._total else None
        return FakePage(items, nxt)

    def __iter__(self):
        cursor: int | None = 0
        while cursor is not None:
            page = self._fetch(cursor)
            yield from page.items
            cursor = page.next_cursor


p = PaginatedNumbers()
print("items:", list(p), "| network calls:", p.fetch_calls)


# --- Mediator: a chat room owns the routing knowledge ------------------------
class ChatRoom:
    def __init__(self) -> None:
        self._members: dict[str, "User"] = {}

    def join(self, user: "User") -> None:
        self._members[user.name] = user

    def broadcast(self, sender: str, message: str) -> list[str]:
        return [f"{name}<-{message}" for name in self._members if name != sender]


class User:
    def __init__(self, name: str, room: ChatRoom) -> None:
        self.name, self.room, self.inbox = name, room, []
        room.join(self)

    def say(self, message: str) -> None:
        self.inbox.append(f"me:{message}")

    def receive(self, payload: list[str]) -> None:
        self.inbox.extend(payload)


room = ChatRoom()
alice, bob, cid = User("alice", room), User("bob", room), User("cid", room)
alice.say("hi")
bob.receive(room.broadcast("alice", "hi"))
print("bob inbox:", bob.inbox)


# --- Chain of Responsibility: approval limits ------------------------------
@dataclass
class Expense:
    amount: int
    purpose: str


class Approver:
    def __init__(self, limit: int, role: str, next_: "Approver | None" = None) -> None:
        self.limit, self.role, self.next = limit, role, next_

    def handle(self, e: Expense) -> str:
        if e.amount <= self.limit:
            return f"{e.purpose} approved by {self.role}"
        if self.next:
            return self.next.handle(e)
        return f"{e.purpose} rejected: exceeds all limits"


chain = Approver(5_000, "coordinator", Approver(25_000, "head", Approver(100_000, "dean")))
for amount in (2_000, 20_000, 90_000, 250_000):
    print(chain.handle(Expense(amount, f"expense {amount}")))

# %% [markdown]
# **Expected output**
#
# ```text
# items: [0, 1, 2, 3, 4, 5, 6, 7] | network calls: 3
# bob inbox: ['alice<-hi']
# expense 2000 approved by coordinator
# expense 20000 approved by head
# expense 90000 approved by dean
# expense 250000 rejected: exceeds all limits
# ```
#
# **Iterator.** `__iter__` as a generator hides pagination completely: `list(p)`
# makes exactly 3 calls for 8 items of size 3 — laziness is observable and testable.
# Python's iterator protocol is the single most-used pattern in the language; you
# get it for free with `yield`.
#
# **Mediator.** Users know the room, not each other: N users with N² potential
# links become N links plus one hub. Trade-off: the mediator can become a God
# Object; in distributed systems it becomes a broker (Module 11).
#
# **Chain of Responsibility.** Each handler knows only its successor; order is
# configuration, not code. **Mistake:** accidentally dropping a request when
# `next` is `None` (here it returns an explicit rejection — always terminate the
# chain with a defined outcome).

# %% [markdown]
# ## 8. Expected Outputs
#
# | Section | Artifact | Verification |
# |---|---|---|
# | 6.2 | usage bar chart | Strategy longest; six patterns at 1 |
# | 7.1 | Singleton | both `is` checks True |
# | 7.2 | factories | 2 parses + 1 error; 2 theme forms |
# | 7.3 | Builder | POST request; GET-with-body rejected |
# | 7.4 | Prototype | deep copy keeps base intact |
# | 7.6 | Decorator | 3 attempts, name preserved |
# | 7.7 | Facade | success + out-of-stock |
# | 7.8 | Proxy | hits 0 then 1; PermissionError |
# | 7.9 | Composite/Bridge | tree + 2 formats |
# | 7.10 | Strategy | four distinct totals |
# | 7.11 | Observer | 5 messages, unsubscribe effective |
# | 7.12 | Command | undo restores exactly |
# | 7.13 | State | 2 transitions, 2 rejections |
# | 7.14 | Template Method | 1 accepted / 1 rejected |
# | 7.15 | Iterator/Mediator/Chain | 3 fetches; 4 approvals |

# %% [markdown]
# ## 9. Step-by-Step Practical Exercise: Document Converter
#
# **Requirement.** A student must convert a report between Markdown, HTML and
# plain text. Sources are files or strings. Outputs may be written to disk or
# printed. Conversion must be logged, and must be reversible for Markdown→plain
# (keep the original).
#
# **Step 1 — identify variation axes.** (a) *source* (file/string), (b) *format*
# (md/html/txt), (c) *sink* (disk/stdout). Three independent axes →
# **Bridge/Strategy** for format, **Adapter** for source, **Strategy** for sink,
# **Decorator** for logging.
#
# **Step 2 — write the protocols** (3 lines each). Resist the urge to create a
# `ConverterFactory`.
#
# **Step 3 — implement one path end-to-end** (`StringSource` → `MdToHtml` →
# `StdoutSink`) and test it before adding others. Working code first.
#
# **Step 4 — add the logging decorator** around the converter; verify the log
# order and that the output is unchanged.
#
# **Step 5 — add `FileSource`** and confirm *no* change to converter or sink.
#
# **Step 6 — score yourself:** how many files did you edit to add the second
# format? 0 or 1 is a pass; 3+ means a missing abstraction.

# %%
from typing import Protocol

class Source(Protocol):
    def read(self) -> str: ...

class Converter(Protocol):
    def convert(self, text: str) -> str: ...

class Sink(Protocol):
    def write(self, text: str) -> None: ...

class StringSource:
    def __init__(self, text: str) -> None: self._t = text
    def read(self) -> str: return self._t

class MdToHtml:
    def convert(self, text: str) -> str:
        out = []
        for line in text.splitlines():
            if line.startswith("## "):
                out.append(f"<h2>{line[3:]}</h2>")
            elif line.startswith("# "):
                out.append(f"<h1>{line[2:]}</h1>")
            elif line.strip():
                out.append(f"<p>{line}</p>")
        return "\n".join(out)

class CollectSink:
    def __init__(self) -> None: self.chunks: list[str] = []
    def write(self, text: str) -> None: self.chunks.append(text)

def pipeline(source: Source, conv: Converter, sink: Sink) -> str:
    text = source.read()
    result = conv.convert(text)
    sink.write(result)
    return result

print(pipeline(StringSource("# Report\n\nBody text"), MdToHtml(), CollectSink()))

# %% [markdown]
# **Deliverables:** `converter.py` with `Source`/`Converter`/`Sink` protocols,
# three formats, two sources, two sinks, a logging decorator; `test_converter.py`
# with ≥10 tests (including "adding a format requires no edit to `pipeline`", proven
# by a test that registers an inline converter); and a `PATTERNS.md` table naming
# which pattern each piece is and **why a simpler alternative was rejected**.

# %% [markdown]
# ## 10. Common Errors and Troubleshooting
#
# | Error | Cause | Fix |
# |---|---|---|
# | `TypeError: 'X' object is not callable` in a decorator | forgot the outer `return decorate`, or applied `@retry` without parentheses | `@retry()` vs `@retry` — read the definition |
# | Decorated function loses its name / pytest can't collect it | missing `functools.wraps` | decorate the wrapper |
# | Singleton state leaks between tests | global instance | inject a fresh instance; reset fixture; prefer no Singleton |
# | `AttributeError` in a Proxy | proxy does not forward every attribute | implement `__getattr__` delegating to the wrapped object, or expose an explicit interface |
# | Strategy never used because `if` remained | selection logic left in the context | move selection to composition root |
# | Endless recursion in Composite | node adds itself, or `size()` recurses on parent | validate `add` (no cycles), keep children one-directional |
# | Observer handlers fire twice | subscribed twice (e.g. per request) | idempotent subscription; unsubscribe in teardown |
# | `copy.copy` still shares nested data | shallow copy | `copy.deepcopy`, or implement `__deepcopy__` |
# | Undo produces wrong text | `undo` recomputes instead of restores | store the exact inverse data |
# | Abstract Factory requires editing 6 factories to add a product | inherent trade-off | switch to a registry of factories, or accept the cost |
#
# **Diagnostic habit:** if you cannot state the pattern's *consequence* (what it
# costs), you are probably applying it by imitation.

# %% [markdown]
# ## 11. Best Practices
#
# - **Name the problem before the pattern.** Write the problem in one sentence; if
#   no pattern's problem matches, do not use one.
# - **Start concrete.** Three duplicated `if` branches, then extract. Patterns
#   discovered from working code are right; patterns designed upfront are guesses.
# - **Prefer the language.** Function strategies, module singletons, generator
#   iterators, `functools` decorators, `contextlib` for resource proxies.
# - **One pattern per problem.** Combined patterns are the top source of
#   impenetrable code.
# - **Document the pattern in the docstring** ("Adapter over LegacySms") so the next
#   reader does not have to infer intent.
# - **Test the seam, not the pattern.** Your tests should survive replacing
#   Strategy with a function.
# - **Watch for the reverse signal:** if a "pattern" needs a comment explaining
#   which of four things it is, delete it.

# %% [markdown]
# ## 12. Summary and Key Takeaways
#
# - Patterns are **named experience**: name + problem + solution + consequences.
# - **Creational** patterns decouple *how* objects are made from *how* they are used;
#   Python often needs only a function or a dataclass.
# - **Structural** patterns decouple *what is composed* from *how it is accessed*;
#   Adapter/Decorator/Proxy/Facade are distinguished by **intent**, not shape.
# - **Behavioural** patterns decouple *who acts* from *when/how*; Strategy is chosen
#   by the client, State is driven by the object itself.
# - Confusion pairs are exam questions and production bugs: Factory Method ⊂ Abstract
#   Factory; Strategy ≠ State; Adapter ≠ Decorator ≠ Proxy ≠ Facade.
# - **Six patterns carry most value**: Strategy, Facade, Adapter, Observer, Builder,
#   Decorator. Learn them deeply.
# - **Over-engineering is the dominant failure.** The decision guide in §4.8 ends
#   with "no pattern needed" for a reason.

# %% [markdown]
# ## 13. Multiple-Choice Questions
#
# *Answer key: `quizzes/SE04_quiz_answers.md`.*
#
# **Q1.** Which pattern guarantees a class has exactly one instance and a global access point?
# A. Factory Method  B. Singleton  C. Prototype  D. Facade
#
# **Q2.** You need to produce `Button` and `Checkbox` that must visually match for
# one of three themes. The best pattern is:
# A. Factory Method  B. Builder  C. Abstract Factory  D. Bridge
#
# **Q3.** A `SortedList` must work with several comparison algorithms chosen by the
# caller at runtime. This is:
# A. State  B. Strategy  C. Template Method  D. Command
#
# **Q4.** Wrapping a legacy `send_text(number, msg)` API behind a `notify(recipient, message)` interface is:
# A. Adapter  B. Decorator  C. Facade  D. Proxy
#
# **Q5.** Adding caching, then authentication, then logging to a repository **without
# subclassing** is best done with:
# A. Composite  B. Decorator  C. Bridge  D. Mediator
#
# **Q6.** The clearest sign you need a Builder rather than keyword arguments is:
# A. more than 3 fields  B. cross-field validation rules that must hold before the object exists
# C. the object is large  D. the constructor is private
#
# **Q7.** A `Command` object is preferred over calling a method directly when you need:
# A. faster execution  B. undo, queueing or logging of requests
# C. fewer classes  D. tighter coupling
#
# **Q8.** Both Composite and Decorator are recursive structures. They differ because:
# A. Composite has multiple homogeneous children; Decorator adds behaviour to one child
# B. Decorator uses inheritance  C. Composite cannot be nested  D. Decorator changes the interface
#
# **Q9.** A pattern that changes the *interface* it wraps is:
# A. Proxy  B. Decorator  C. Adapter  D. Facade
#
# **Q10.** The most common failure when applying design patterns is:
# A. using too few classes  B. applying patterns speculatively to simple code
# C. using Python instead of Java  D. writing tests first

# %% [markdown]
# ## 14. Short-Answer Questions
#
# 1. State the four elements of a pattern and explain why "consequences" is the one
#    most often omitted by students.
# 2. Give a Python-specific argument for why Singleton is usually unnecessary, and
#    one situation where it (or an equivalent) is still justified.
# 3. Distinguish Strategy from State using a traffic-light example, naming who
#    triggers the change in each.
# 4. Explain the "Cartesian product of subclasses" symptom and which pattern
#    removes it.
# 5. Why must an `undo()` restore rather than recompute? Give a counter-example
#    where recomputation breaks.

# %% [markdown]
# ## 15. Scenario-Based Questions
#
# **S1.** A notification subsystem must send email, SMS and push, and each channel
# has providers that can be swapped. Additionally, all sends must be logged and
# retried. Name the patterns you would use for each concern, sketch the
# composition, and state what you would *not* abstract.
#
# **S2.** An order service has grown a 300-line `if status == ...` block in five
# methods. Propose a State-based refactor, including how you would migrate without
# a big-bang rewrite and how you would test the transition table.
#
# **S3.** Your team lead proposes an Abstract Factory for "database, cache and
# queue" so the product can switch clouds. You have one cloud and no migration
# plan. Write a 150-word reply evaluating the proposal against YAGNI and stating
# the smallest design that keeps the option open.
#
# **S4.** A `ReportGenerator` needs (report type × output format × data source).
# Compare subclassing, Bridge, and Bridge+Strategy on class count for 3×4×2 and
# recommend one with justification.
#
# **S5.** Your observer-based event bus has caused an incident: a handler published
# an event inside a transaction that later rolled back, and downstream systems
# acted on data that never existed. Diagnose the design error and propose the
# pattern-level fix (and the module where it is covered in depth).

# %% [markdown]
# ## 16. Programming Exercises
#
# **P1 (basic).** Implement `Logger` as a module-level singleton and as an injected
# object. Write two tests that demonstrate the leakage problem with the singleton
# version (state carried between tests) and its absence with injection.
#
# **P2 (intermediate).** Implement a `Cache` decorator with `ttl_seconds`,
# `max_entries` and a `clock` parameter (injectable). It must be usable on methods
# and functions, preserve `__name__`, and expose `cache_info()`. Test expiry and
# eviction with a fake clock — no `time.sleep`.
#
# **P3 (advanced).** Build a tiny workflow engine using **Command + State + Chain
# of Responsibility**: steps are commands, the engine keeps a state machine of the
# workflow, and approval steps form a chain. Include `undo_all()` and a
# `to_dict()`/`from_dict()` round-trip so runs are resumable. ≥15 tests.

# %% [markdown]
# ## 17. Assignment
#
# **Assignment SE04 — Pattern Catalogue for Your Domain (100 marks)**
#
# Choose a domain (library, hostel, canteen, transport, hospital queue). For **six**
# patterns — at least two from each family — produce a catalogue entry:
#
# | Field | Requirement | Marks (per entry) |
# |---|---|---|
# | Problem | one paragraph, with the forces in tension | 3 |
# | Intent | one sentence | 1 |
# | Structure | Mermaid class diagram | 3 |
# | Participants | each role mapped to a named class | 2 |
# | Implementation | runnable Python, ≤60 lines | 4 |
# | Application | a concrete requirement from your domain | 2 |
# | Consequences | ≥2 benefits **and ≥2 liabilities** | 3 |
# | Mistakes | one realistic implementation error and how a test catches it | 2 |
#
# Then add a **decision guide** (a table or flowchart) for your domain and a
# 300-word section titled *"Three patterns I deliberately did not use, and why"* —
# which is worth 10 marks and is where most students lose marks by refusing to
# admit over-engineering.

# %% [markdown]
# ## 18. Further Reading and References
#
# **Books**
# - Gamma, E., Helm, R., Johnson, R., Vlissides, J. *Design Patterns: Elements of
#   Reusable Object-Oriented Software*, Addison-Wesley, 1994. (The GoF catalogue;
#   read the six most common patterns in full.)
# - Freeman, E., Robson, E., Bates, B., Sierra, K. *Head First Design Patterns*,
#   2nd ed., O'Reilly, 2020. (Best first read; Java examples, concepts transfer.)
# - Fowler, M. *Patterns of Enterprise Application Architecture*, Addison-Wesley,
#   2002. (Repository, Unit of Work, Data Mapper, Identity Map — essential for
#   Module 8.)
# - Nystrom, R. *Game Programming Patterns*, Genever Benning, 2014. Free online at
#   <https://gameprogrammingpatterns.com/> — unusually honest about trade-offs.
# - Gamma et al., "Design Patterns 15 Years Later" (interview, 2009) — on
#   over-use, available in *InformIT*.
#
# **Official documentation**
# - `functools` (wraps, lru_cache, singledispatch) —
#   <https://docs.python.org/3/library/functools.html>
# - `copy` (shallow vs deep) — <https://docs.python.org/3/library/copy.html>
# - `contextlib` — <https://docs.python.org/3/library/contextlib.html>
# - `abc` — <https://docs.python.org/3/library/abc.html>
#
# **Next:** `SE05_UML_and_Software_Modeling.ipynb` — how to communicate these
# structures before writing them.
