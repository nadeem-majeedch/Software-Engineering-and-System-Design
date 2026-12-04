# Quiz 03 — SOLID Principles and Clean Code

**Module 03 · 10 MCQs + 5 scenario questions · 20 minutes · Open book**

## Part A — Multiple choice

**1.** SRP is best tested by asking:
(a) is the class under 200 lines? (b) how many different actors could request a change to it?
(c) does it have one method? (d) is it in its own file?

**2.** A growing `if/elif` chain on `customer_type` most directly violates:
(a) SRP (b) OCP (c) LSP (d) ISP

**3.** A subclass that raises `NotImplementedError` for an inherited method is:
(a) good practice (b) an LSP violation (c) required by ABCs (d) a DIP violation

**4.** Interface segregation is about:
(a) splitting every interface into single methods (b) not forcing clients to depend on methods
they do not use (c) making interfaces private (d) using `Protocol` instead of `ABC`

**5.** Dependency inversion says high-level policy should depend on:
(a) the database schema (b) abstractions it owns (c) concrete adapters (d) configuration files

**6.** "DRY" most accurately means:
(a) no duplicated lines of code (b) one authoritative representation of each piece of knowledge
(c) every function used twice (d) no copy-paste in tests

**7.** Two 8-line functions that look identical but change for different business reasons should
probably be:
(a) merged to satisfy DRY (b) kept separate (c) moved to a base class (d) replaced by a
parameter

**8.** A boolean parameter that switches a function between two behaviours is a smell because:
(a) booleans are slow (b) it hides two behaviours behind one name and multiplies the state space
(c) Python has no booleans (d) it breaks type checking

**9.** YAGNI argues against:
(a) writing tests (b) building abstractions for requirements you do not have (c) code reviews
(d) documentation

**10.** The main risk of applying SOLID maximally to a 300-line script is:
(a) slower runtime (b) indirection and wiring that outweigh the benefit (c) losing type hints
(d) violating SRP

## Part B — Scenario questions

**B1.** A class `InvoiceService` imports `psycopg2`, builds SQL strings, computes tax, and sends
email. Name the SOLID violations and give the three smallest refactorings, in order.

**B2.** Your colleague adds a `Discount` base class with five subclasses for five discount types,
each overriding `apply`. Is this OCP? What would you ask before approving it?

**B3.** A test double for `Repository` must implement 14 methods, 12 of which raise
`NotImplementedError`. What principle is violated, what does it cost the team, and what is the
fix?

**B4.** A function is 60 lines with three comment blocks. Rewrite it (in prose) as smaller
functions and explain which comments became unnecessary and which must survive.

**B5.** You inherit a module with no tests. Explain how you would refactor it safely, in what
order, and why "add a test first" is not always possible immediately.
