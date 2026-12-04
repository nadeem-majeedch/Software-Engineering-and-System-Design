# Lab 12 — A Design Document with Numbers

**Module:** 12 · **Time:** 4 hours · **Weight:** 10 marks

## Objectives

1. Convert a product description into capacity numbers with explicit assumptions.
2. Identify the first bottleneck by computing utilisation, not by intuition.
3. Choose a scaling strategy and state its cost.
4. Produce a design document a reviewer can challenge on evidence.

## Background

The university wants an **online examination system** for 3 000 concurrent students, three
exam windows per year. Requirements: deliver a timed paper, autosave answers, accept
submissions, auto-grade objective questions, and keep results tamper-evident.

Use the Module 12 method: requirements → constraints → capacity → APIs → data model →
architecture → bottlenecks → scaling → failures → trade-offs.

## Required tools

- Python 3.10+ for the capacity model (standard library is enough).
- Notebook `notebooks/SE12_System_Design_and_Scalability.ipynb`.

## Tasks

### Task 1 — Assumptions and capacity (2 marks)

Complete this table with your own numbers and **show the arithmetic**:

| Quantity | Formula | Your value |
|---|---|---|
| Exam windows per year | given | 3 |
| Concurrent students | given | 3 000 |
| Autosave interval | your choice | ? |
| Autosave writes/s (peak) | students ÷ interval × peak factor | ? |
| Paper size | your choice | ? |
| Bytes delivered at exam start | students × paper size | ? |
| Answer storage/year | writes × record size × windows | ? |
| Submit burst | students ÷ window | ? |

Then state the single assumption you are least confident about and how you would validate it.

### Task 2 — API and data model (2 marks)

Define 5–6 endpoints with methods, status codes and idempotency. Define the tables with keys
and one index that exists for a specific query (name the query). State your consistency choice
for each of: the paper (must not leak early), an autosaved answer, the final submission, the
result.

### Task 3 — Architecture (2 marks)

Draw the architecture (Mermaid or PlantUML) showing: CDN/edge, load balancer, application,
cache, database, queue and grader. Mark the **read path** and the **write path** separately,
and annotate where a cache or a queue introduces staleness or delay.

### Task 4 — Bottleneck analysis (2 marks)

Model at least five components with capacities and compute utilisation at your peak. Print a
table like the notebook's §7.5. State:

- the first component to saturate;
- the cheapest change that raises that ceiling;
- the load at which the *second* component becomes the limit.

### Task 5 — Failures and trade-offs (2 marks)

For each failure, state the user-visible symptom, detection, and mitigation:

1. the database primary fails during an exam;
2. a student's connection drops for two minutes;
3. the grader queue backs up for 20 minutes;
4. the cache is cold at exam start;
5. a submission is retried three times by the client.

Then write three trade-off statements in the form "we accept X to get Y, because Z".

## Expected results

| Artefact | Quality bar |
|---|---|
| Capacity table | arithmetic visible; peak factor stated; weakest assumption named |
| API/data model | idempotent submission; an index justified by a named query |
| Architecture | read/write paths distinguished; staleness marked |
| Bottleneck table | ≥ 5 components; first limit identified with numbers |
| Failure table | symptom + detection + mitigation for all five |
| Trade-offs | three statements with an explicit accepted cost |

## Testing instructions

Your capacity model is a small program or spreadsheet: run it with your peak numbers _and_
with 3× peak. If the design only works at exactly one load, it is not a design. Include both
outputs in the document.

## Deliverables

`design.md` (≤ 6 pages) with all five tasks, `capacity.py` or `capacity.md` with the model, and
diagram sources.

## Assessment criteria

| Criterion | Marks |
|---|---|
| Capacity estimation with visible arithmetic and stated assumptions | 2 |
| API and data model consistent, idempotent submit, justified index | 2 |
| Architecture distinguishes read/write paths and marks staleness | 2 |
| Bottleneck analysis computed, not asserted | 2 |
| Failure analysis and trade-offs specific and honest | 2 |

## Extension activities

1. Cost the design: price per exam window at your cloud provider's published rates, and state
   which component dominates.
2. Add a second region and show what changes for the "paper must not leak" requirement.
3. Redesign for 30 000 concurrent students and list what breaks first.
