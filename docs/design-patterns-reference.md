# Design Patterns Reference

Patterns are **named solutions to recurring design problems**, with consequences. The
value is the shared vocabulary; the danger is treating them as goals. A pattern you
cannot justify in one sentence ("we need to vary the algorithm at runtime, so a strategy")
is a pattern you should not add.

## Selection guide

| Problem in one sentence | Pattern | Typical alternative |
|---|---|---|
| Ensure one instance with controlled access | Singleton | module-level instance (usually enough in Python) |
| Create objects without naming the concrete class | Factory Method | a plain function returning an object |
| Create families of related objects | Abstract Factory | factory functions + registry |
| Build a complex object step by step | Builder | keyword arguments with defaults |
| Create new objects by copying a prototype | Prototype | `copy.deepcopy`, or a value object |
| Use an existing class with an incompatible interface | Adapter | rewrite the caller (if you own it) |
| Add behaviour to individual objects without subclassing | Decorator | subclassing (if behaviour is static) |
| Simplify a complicated subsystem | Facade | a well-designed module API |
| Control access / add lazy loading / caching | Proxy | caching at the caller |
| Treat single and composite objects uniformly | Composite | recursion over nested dicts (if shallow) |
| Decouple an abstraction from its implementation | Bridge | fewer dimensions |
| Swap an algorithm at runtime | Strategy | an `if/elif` for 2 stable cases |
| Notify many objects about state changes | Observer | direct calls (if one listener) |
| Encapsulate a request as an object | Command | a closure (often enough) |
| Change behaviour with internal state | State | an enum + `if` for 2 states |
| Fix the algorithm skeleton, vary steps | Template Method | a function taking callables |
| Traverse a collection without exposing structure | Iterator | `__iter__` (built in) |
| Centralise complex communication between objects | Mediator | message bus |
| Let several handlers try to process a request | Chain of Responsibility | a loop over handlers (structurally the same) |

## Creational

### Singleton
- **Intent:** exactly one instance, globally accessible.
- **Structure:** private constructor + static accessor (in Python: `__new__` guard or a
  module attribute).
- **Cost:** global state, hidden dependencies, painful tests. In Python, **a module is
  already a singleton** — prefer that.
- **Use when:** a genuine single resource (a hardware handle, a connection registry) whose
  multiple instantiation causes wrong behaviour.

### Factory Method
- **Intent:** let subclasses/functions decide which concrete type to instantiate.
- **Structure:** creator method/function returning a product interface.
- **Distinguish from Abstract Factory:** Factory Method creates **one** product; Abstract
  Factory creates a **family** of related products that must be consistent.

### Abstract Factory
- **Intent:** create families (button + checkbox) without naming concrete classes.
- **Cost:** adding a new product kind changes every factory.

### Builder
- **Intent:** construct a complex object step by step; separate construction from
  representation.
- **Use when:** many optional parameters, or an immutable object built in stages.
- **Python note:** keyword arguments cover ~80 % of builder use cases.

### Prototype
- **Intent:** create new objects by cloning a configured instance.
- **Cost:** shallow vs deep copy semantics; aliasing bugs.

## Structural

### Adapter
- **Intent:** make an existing interface usable where another is expected.
- **Cost:** an adapter hides the wrapped API's real semantics (errors, pagination,
  idempotency) — document them.

### Decorator
- **Intent:** attach responsibilities to an object dynamically.
- **Python:** `functools.wraps` + closures; also used for caching, auth, timing.
- **Cost:** deep stacks are hard to debug; order matters.

### Facade
- **Intent:** one simplified interface over a subsystem.
- **Cost:** can become a god object; keep it thin.

### Proxy
- **Intent:** a surrogate controlling access to an object (lazy, remote, protective,
  caching).
- **Distinguish from Decorator:** proxy controls *access*; decorator *adds behaviour*.

### Composite
- **Intent:** part-whole hierarchies treated uniformly (files and folders).
- **Cost:** over-general interfaces; hard to restrict operations per node type.

### Bridge
- **Intent:** separate abstraction from implementation so both vary independently.
- **Cost:** two hierarchies to maintain; rarely worth it for one dimension.

## Behavioural

### Strategy
- **Intent:** interchangeable algorithms behind one interface.
- **Cost:** the caller must choose; consider a default.

### Observer
- **Intent:** one-to-many notification with loose coupling.
- **Cost:** ordering, error isolation, memory leaks from unremoved listeners; in
  distributed systems this becomes pub/sub and gains delivery semantics.

### Command
- **Intent:** request as an object — enables queueing, undo, logging.
- **Cost:** one class per operation; undo requires storing inverse operations.

### State
- **Intent:** behaviour changes when internal state changes; transitions are explicit.
- **Distinguish from Strategy:** Strategy is chosen by the *client* and usually stable;
  State transitions are driven *internally* by events.

### Template Method
- **Intent:** fixed algorithm skeleton, overridable steps.
- **Cost:** inheritance coupling; a strategy/composition version is often better.

### Iterator
- **Intent:** sequential access without exposing representation.
- **Python:** `__iter__`/`__next__`; prefer generators.

### Mediator
- **Intent:** centralise many-to-many communication.
- **Cost:** the mediator becomes complex and critical.

### Chain of Responsibility
- **Intent:** pass a request along handlers until one handles it.
- **Cost:** no guarantee of handling; debugging requires tracing the chain.

## Pairs students confuse

| Pair | Difference in one line | Test question |
|---|---|---|
| Factory Method vs Abstract Factory | one product vs a consistent family | "Do the created objects have to match each other?" |
| Strategy vs State | chosen externally vs transitions internally | "Who decides the next behaviour?" |
| Adapter vs Decorator | changes the interface vs adds behaviour | "Does the interface stay the same?" |
| Proxy vs Decorator | controls access vs extends behaviour | "Is the extra object a gatekeeper or an enhancement?" |
| Facade vs Adapter | simplifies many classes vs converts one interface | "One class or a subsystem?" |
| Template Method vs Strategy | inheritance vs composition | "Would you rather subclass or inject?" |

## Anti-patterns to name in review

| Anti-pattern | Symptom |
|---|---|
| God object | one class knows everything |
| Golden hammer | the same pattern for every problem |
| Poltergeist | classes that only forward calls |
| Lava flow | dead code nobody dares delete |
| God service (microservices) | one service owns half the domain |
| Anemic domain model | data classes + services that hold all the rules (sometimes correct, often accidental) |
| Cargo cult | pattern applied because it is famous |

## Using Python idioms instead of patterns

| Pattern | Python idiom |
|---|---|
| Singleton | module attribute |
| Strategy | function parameter / first-class function |
| Command | closure or `functools.partial` |
| Iterator | generator |
| Template Method | function accepting callables |
| Observer | a list of callables, or `blinker`-style signals |
| Factory | function returning a value |

**Teaching point:** in a language where functions are values, several GoF patterns
collapse into parameters. Knowing the pattern tells you *why* the parameter works; using
the idiom keeps the code short. Both matter.
