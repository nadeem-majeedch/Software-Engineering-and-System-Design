# Quiz 05 — UML and Software Modeling

**Module 05 · 10 MCQs + 5 scenario questions · 20 minutes · Open book**

## Part A — Multiple choice

**1.** The diagram that answers "who uses the system and for what" is:
(a) class (b) use case (c) component (d) deployment

**2.** In `Student "1" --> "0..*" Enrolment`, one student can have:
(a) exactly one enrolment (b) zero or more enrolments (c) at most one active enrolment
(d) many students

**3.** A filled diamond denotes:
(a) aggregation (b) composition (c) generalization (d) dependency

**4.** `«include»` between use cases means the included behaviour is:
(a) optional (b) always part of the base use case (c) a separate actor (d) an extension point

**5.** A realization relationship is drawn as:
(a) solid line with hollow triangle (b) dashed line with hollow triangle (c) filled diamond
(d) dashed arrow

**6.** The best diagram for showing message order including an alternative path is:
(a) activity (b) sequence (c) state machine (d) package

**7.** A state machine is appropriate when:
(a) many objects interact over time (b) one object's behaviour depends on its lifecycle state
(c) the deployment topology matters (d) you need class multiplicities

**8.** A cycle between packages in a package diagram indicates:
(a) a rendering error (b) a design problem: dependencies should point one way (c) composition
(d) nothing, cycles are normal

**9.** A deployment diagram should show:
(a) classes and their methods (b) nodes, artefacts and communication paths with protocols
(c) use cases and actors (d) database normal forms

**10.** An object diagram is most useful for:
(a) proving the class model can be instantiated (b) showing message order (c) deployment
(d) requirements traceability

## Part B — Scenario questions

**B1.** You are asked to document an existing system with no diagrams and one week available.
Which two diagrams do you produce, and what do you deliberately leave out?

**B2.** A colleague draws a class diagram with 40 classes, no multiplicities and no captions.
Explain two concrete problems this causes for a new developer and what you would ask for first.

**B3.** Model "student drops a course" as a sequence diagram in prose: name the participants,
the messages, and the alternative where the drop deadline has passed.

**B4.** Your state machine for `Enrolment` has nine states. What does that suggest, and what
would you check before adding more?

**B5.** Explain why an aggregation diamond is often over-used, and when a plain association is the
better choice.
