# Quiz 04 — Design Patterns

**Module 04 · 10 MCQs + 5 scenario questions · 20 minutes · Open book**

## Part A — Multiple choice

**1.** The primary value of a design pattern is:
(a) reusable code you can paste (b) a shared name for a recurring problem and its trade-offs
(c) faster execution (d) fewer classes

**2.** Factory Method differs from Abstract Factory in that it:
(a) is creational and the other is structural (b) creates one product, while Abstract Factory
creates a consistent family (c) cannot return interfaces (d) requires inheritance

**3.** A `Protocol` plus two interchangeable algorithm classes is most likely:
(a) State (b) Strategy (c) Command (d) Template Method

**4.** Behaviour that changes when an object's internal status changes, driven by its own events,
is: (a) Strategy (b) State (c) Observer (d) Mediator

**5.** Wrapping a class to add logging and caching while keeping the same interface is:
(a) Adapter (b) Decorator (c) Proxy (d) Facade

**6.** Converting a third-party SDK's `dispatch_message(to, text, sender)` into your
`Channel.send(notification)` is: (a) Adapter (b) Bridge (c) Proxy (d) Composite

**7.** A Proxy differs from a Decorator because a Proxy:
(a) adds behaviour (b) controls access to the subject (c) changes the interface (d) is always
remote

**8.** The main risk of the Singleton pattern in Python is:
(a) it is not possible (b) global mutable state that hides dependencies and complicates tests
(c) it is too slow (d) it breaks inheritance

**9.** `functools.partial` is closest to which pattern?
(a) Command (b) Observer (c) Iterator (d) Builder

**10.** In a code review, a pattern added "because it is best practice" with no variation point
should be: (a) approved (b) questioned and probably removed (c) replaced by a Singleton
(d) documented as technical debt

## Part B — Scenario questions

**B1.** You must support three export formats (CSV, JSON, PDF) and expect a fourth next year.
Which pattern, what is its structure, and what is the cost of adding the fourth format?

**B2.** Your team uses a Singleton for the database connection "for convenience". Describe two
concrete problems this causes in tests and one alternative.

**B3.** Explain the difference between Strategy and State using a concrete subscription example,
and say who decides the next behaviour in each.

**B4.** A `Report` class has methods `render_csv`, `render_pdf`, `render_html` with duplicated
formatting logic. Which two patterns are candidates, and which do you choose if the formats share
most of the structure?

**B5.** A notification system has one listener today; the team adds Observer "for the future".
Give one argument for and one against, and state the condition under which you would accept it.
