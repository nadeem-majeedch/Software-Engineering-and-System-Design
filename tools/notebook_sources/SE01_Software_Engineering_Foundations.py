# %% [markdown]
# # SE01 — Software Engineering Foundations
#
# **Software Engineering and System Design · Module 1 of 13 · 8 study hours**
#
# ---
#
# ## 1. Introduction
#
# Every non-trivial program that survives contact with real users is more than
# code. It is a *product*: it has stakeholders, a budget, a lifetime measured in
# years, a support burden, a security surface, and a team that changes over time.
# Software engineering is the discipline that makes such products buildable,
# changeable and trustworthy.
#
# This module establishes the vocabulary and the process models that the rest of
# the course depends on. By the end you will be able to look at a software idea
# and answer four questions that recur in every later module:
#
# 1. **What problem are we solving, for whom, under what constraints?**
# 2. **Which lifecycle model fits those constraints?**
# 3. **How do we express requirements so that they can be verified?**
# 4. **What does "quality" mean for this system, specifically?**
#
# > **A caution about vocabulary.** In casual speech "software engineering"
# > means "writing code well". In this course it means something narrower and
# > larger: *the systematic application of engineering approaches to the
# > development of software* (ISO/IEC/IEEE 24765). Good code is necessary but
# > nowhere near sufficient — a beautifully written program that solves the
# > wrong problem is an engineering failure.

# %% [markdown]
# ## 2. Learning Objectives
#
# After completing this module you will be able to:
#
# | # | Objective | Bloom's level |
# |---|---|---|
# | LO1.1 | Define software engineering and distinguish a *program*, a *software product*, and a *software system*. | Remember / Understand |
# | LO1.2 | Evaluate software quality against the ISO/IEC 25010 product-quality characteristics. | Analyse |
# | LO1.3 | Compare Waterfall, V-model, iterative/incremental, Spiral, Agile (Scrum/Kanban) and DevOps on risk, feedback and change cost. | Analyse |
# | LO1.4 | Write functional and non-functional requirements that are testable. | Apply |
# | LO1.5 | Perform a lightweight feasibility analysis (technical, economic, operational, schedule, legal). | Apply |
# | LO1.6 | Explain technical debt, its interest, and its relationship to maintenance cost. | Understand |
# | LO1.7 | Identify ethical obligations in a software engineering scenario (ACM/IEEE-CS Code of Ethics). | Evaluate |

# %% [markdown]
# ## 3. Prerequisites
#
# - Basic Python: variables, functions, lists/dicts, `for`/`if`, importing a module.
# - Comfort running a Jupyter cell (`Shift+Enter`).
# - No prior exposure to project management, UML or web development is assumed.
#
# **Environment.** Python 3.11+ with `numpy` and `matplotlib` (both listed in
# `requirements.txt`). Every cell in this notebook is offline and deterministic;
# random generators are seeded.

# %% [markdown]
# ## 4. Detailed Conceptual Explanations
#
# ### 4.1 What is software engineering?
#
# Fred Brooks' distinction is still the clearest entry point. In *No Silver
# Bullet* (1987) he separates:
#
# - **Accidental complexity** — difficulty that comes from our tools: slow
#   compilers, awkward languages, missing libraries. It shrinks as tooling
#   improves.
# - **Essential complexity** — difficulty inherent in the problem domain: the
#   fact that university enrolment rules genuinely are convoluted, that
#   payments must reconcile, that users change their minds.
#
# Software engineering exists because accidental complexity is only part of the
# job. No tool removes essential complexity; only *design* manages it.
#
# ISO/IEC/IEEE 24765 defines software engineering as "the application of a
# systematic, disciplined, quantifiable approach to the development, operation,
# and maintenance of software". Three words carry the weight:
#
# - **systematic** — repeatable process, not heroics;
# - **disciplined** — constraints accepted deliberately (version control, review, tests);
# - **quantifiable** — we measure defects, lead time, coverage, latency, cost.
#
# ### 4.2 Program vs product vs system
#
# | Concept | Definition | Example | Key concern |
# |---|---|---|---|
# | Program | Executable instructions solving a computational problem | `def gcd(a, b): ...` | correctness |
# | Software product | Program + documentation + installation + support + licensing, delivered to users | A released mobile app | usability, support, evolution |
# | Software system | Interacting products and infrastructure delivering a business capability | University portal + auth + payments + reporting | integration, reliability, operability |
#
# The distinction matters economically. A program's cost is dominated by
# construction; a product's cost is dominated by *change* — bug fixes, new
# features, dependency upgrades, migrations. Industry data (and every
# maintenance-cost study since the 1970s) place 60–80 % of lifetime effort after
# first release. Section 4.12 quantifies why.
#
# ### 4.3 Characteristics of quality software
#
# ISO/IEC 25010 groups product quality into eight characteristics. Learn them as
# *forces that trade off against each other*, not as a checklist:
#
# | Characteristic | Question it answers | Typical tension |
# |---|---|---|
# | Functional suitability | Does it do the right things, correctly? | vs. time-to-market |
# | Performance efficiency | How fast, with how few resources? | vs. maintainability |
# | Compatibility | Does it coexist with other systems? | vs. simplicity |
# | Usability | Can the intended users succeed? | vs. feature richness |
# | Reliability | Does it keep working under faults? | vs. cost |
# | Security | Is confidentiality/integrity/availability protected? | vs. usability |
# | Maintainability | How cheaply can it be changed? | vs. short-term speed |
# | Portability | How easily can it move environments? | vs. platform-specific tuning |
#
# A requirement that says "the system must be reliable" is not a requirement; it
# is a wish. "The system must be available 99.9 % of the time measured monthly,
# excluding announced maintenance" is a requirement — it can be tested and it
# costs money. Every non-functional requirement (NFR) must eventually become a
# number with a measurement method.
#
# ### 4.4 Software engineering principles
#
# Sommerville's seven principles are a useful checklist when a process feels
# wrong:
#
# 1. **Rigor and formality** — use structure proportional to risk.
# 2. **Separation of concerns** — one module, one reason to exist (Module 3).
# 3. **Modularity** — boundaries that can be changed independently.
# 4. **Abstraction** — hide detail behind a stable interface.
# 5. **Anticipation of change** — expect requirements and platforms to move.
# 6. **Generality** — solve the class of problem, but *only* the class you have.
# 7. **Incremental development** — deliver in slices, learn between them.
#
# ### 4.5 The software development lifecycle (SDLC)
#
# An SDLC is the set of phases a product passes through. The name of the phases
# varies (requirements/analysis, design, implementation, testing, deployment,
# maintenance), but the *activities* are universal: elicit, decide, build,
# verify, release, evolve.
#
# The interesting question is never "what are the phases?" but:
#
# - **How many times do we traverse them, and in what order?**
# - **How much work happens before the first feedback?**
# - **How expensive is a change made at each point?**
#
# ### 4.6 Waterfall
#
# Phases execute once, sequentially; each phase's output is the next phase's
# input. Formally described by Royce (1970) — *who presented it as flawed and
# recommended iterating*. That historical detail is worth remembering: the
# "Waterfall model" is famous largely as a straw man.
#
# **Works when** requirements are stable and knowable in advance, the domain is
# well understood (regulated, safety-critical documentation regimes), and
# delivery is contract-based with fixed scope.
#
# **Fails when** feedback arrives late. A defect in a requirement discovered
# after release costs orders of magnitude more than one caught in review
# (Section 4.11 measures this).
#
# ### 4.7 V-model
#
# The V-model folds the waterfall into a V: each *construction* level on the
# left has a matching *verification* level on the right.
#
# | Left (specification) | Right (verification) |
# |---|---|
# | Requirements analysis | Acceptance testing |
# | System design | System testing |
# | Architecture design | Integration testing |
# | Module design | Unit testing |
#
# Its real contribution is **test planning symmetry**: writing the acceptance
# test while writing the requirement forces the requirement to be testable. This
# idea survives in modern practice as "define done before you start".
#
# ### 4.8 Iterative and incremental development
#
# - **Incremental** = building the product in pieces (each increment adds functionality).
# - **Iterative** = refining the same piece repeatedly (each iteration improves it).
#
# Most real processes are both. Each iteration passes through all phases at small
# scale: a little analysis, a little design, code, test, and — crucially — a
# demonstrable result. Learning is the point: you buy information early by
# accepting rework later.
#
# ### 4.9 Spiral model
#
# Boehm's (1988) risk-driven model. Each loop has four quadrants:
# **determine objectives → identify and resolve risks → develop and verify →
# plan the next iteration**. Loops grow outward (prototype → ... → operational
# system). Expensive, but appropriate where risk dominates: novel technology,
# safety-critical systems, large procurement. Its lasting legacy is
# **explicit risk analysis as a first-class activity**.
#
# ### 4.10 Agile software development
#
# The 2001 Agile Manifesto states four value preferences:
#
# 1. Individuals and interactions over processes and tools
# 2. Working software over comprehensive documentation
# 3. Customer collaboration over contract negotiation
# 4. Responding to change over following a plan
#
# Note the phrasing: *over*, not *instead of*. Agile processes are still
# disciplined; they simply shorten the feedback loop and make the plan cheap to
# revise. Agile is not "no documentation" and not "no design" — it is design in
# small, reversible steps with frequent verification.
#
# #### Scrum (framework, not a methodology)
#
# - **Roles:** Product Owner (what/why, owns the backlog), Scrum Master (process
#   facilitator, removes impediments), Developers (how).
# - **Artifacts:** Product Backlog, Sprint Backlog, Increment; plus a
#   Definition of Done.
# - **Events:** Sprint (fixed 1–4 week timebox), Sprint Planning, Daily Scrum,
#   Sprint Review, Sprint Retrospective.
# - **Core metric:** a *potentially shippable* increment every sprint.
#
# #### Kanban (flow system)
#
# Kanban has no timeboxes and no prescribed roles. It visualises work on a board
# with explicit **WIP limits** per column, and optimises *flow*: cycle time,
# throughput, and little's law (WIP = throughput × cycle time). Use Kanban when
# work arrives continuously (support, operations, platform teams) rather than in
# planned batches.
#
# **Scrum vs Kanban in one line:** Scrum optimises *commitment and cadence*;
# Kanban optimises *flow and responsiveness*. Teams frequently blend them
# ("Scrumban": sprint cadence with WIP-limited flow).
#
# ### 4.11 DevOps
#
# DevOps is the removal of the wall between "build" and "run". It is a set of
# practices (continuous integration, continuous delivery, infrastructure as code,
# observability, blameless postmortems) plus a cultural claim: *the team that
# builds a service operates it*, so operability is designed in rather than
# discovered in production.
#
# DORA's four key metrics are the standard measurement:
#
# | Metric | What it measures |
# |---|---|
# | Deployment frequency | throughput |
# | Lead time for changes | throughput |
# | Change failure rate | quality |
# | Time to restore service (MTTR) | resilience |
#
# ### 4.12 Software project management
#
# Four variables are coupled; you may fix three, never four: **scope, time,
# cost, quality**. The classic project failure mode is accepting a fixed scope,
# a fixed date and a fixed team, then silently paying with quality — which
# reappears later as technical debt and defects.
#
# Estimation techniques worth knowing: analogous estimation, three-point
# (PERT) estimation, planning poker, and reference-class forecasting. All of them
# are *probabilistic*; a single-point estimate is a lie with a decimal place.
#
# ### 4.13 Requirements: functional and non-functional
#
# A **functional requirement** states a behaviour: "A student may enrol in a
# course only if prerequisites are satisfied."
#
# A **non-functional requirement** states a constraint on how well the system
# performs those behaviours: performance, scalability, security, availability,
# maintainability, usability, legal compliance, portability.
#
# **FURPS+** is a handy NFR taxonomy: **F**unctionality, **U**sability,
# **R**eliability, **P**erformance, **S**upportability, plus (+) design,
# implementation, interface and physical constraints.
#
# A requirement is *well-formed* when it is: necessary, unambiguous, complete,
# consistent, verifiable, feasible, traceable and prioritised. Section 9 gives
# you a tool that flags the most common defects automatically.
#
# ### 4.14 Feasibility analysis
#
# Five dimensions, each with a different "no":
#
# | Dimension | Question | Output |
# |---|---|---|
# | Technical | Can we build it with known technology and our skills? | risk list, spikes |
# | Economic | Is the return worth the cost? | cost–benefit, NPV, payback |
# | Operational | Will users and staff actually adopt it? | change-management plan |
# | Schedule | Can it be delivered by the needed date? | milestone plan |
# | Legal/ethical | Are we allowed to do this with this data? | compliance checklist |
#
# ### 4.15 Software documentation
#
# Documentation is a *product artifact with a reader and a maintenance cost*.
# Four kinds, each with a different audience:
#
# 1. **User documentation** — how to accomplish tasks (tutorials, reference).
# 2. **Operations documentation** — how to run it (runbooks, dashboards, alerts).
# 3. **Design documentation** — why it is shaped this way (ADRs, diagrams, this course).
# 4. **Process documentation** — how the team works (DoD, review policy).
#
# The "why" documents age best; the "how" documents age fastest. That is why
# Architecture Decision Records (Module 9) are worth their weight.
#
# ### 4.16 Software maintenance
#
# Four categories (ISO/IEC 14764), with typical effort shares for long-lived systems:
#
# | Type | Purpose | Typical share |
# |---|---|---|
# | Corrective | fix defects | 20 % |
# | Adaptive | respond to environment change (OS, library, law) | 25 % |
# | Perfective | add/improve features | 50 % |
# | Preventive | reduce future cost (refactor, upgrade) | 5 % |
#
# Some definitions of "maintenance" exclude perfective work, which is why you
# will see different numbers in different textbooks. Treat the *ordering* as the
# reliable fact: most post-release effort goes into change, not repair.
#
# ### 4.17 Technical debt
#
# A metaphor from Ward Cunningham: a shortcut taken now creates a future
# obligation, exactly like borrowing money. Debt is not automatically bad —
# taking a loan to ship a time-critical feature can be rational. It becomes
# destructive when it is **invisible** (nobody tracks it), **unmanaged** (no
# repayment plan), and **compounding** (new work is built on the shortcut).
#
# Debt types: deliberate/reckless, deliberate/prudent, inadvertent/prudent,
# inadvertent/reckless. Only the *inadvertent/reckless* quadrant is a process
# defect; the others are engineering judgement calls that must be recorded.
#
# ### 4.18 Software engineering ethics
#
# The ACM/IEEE-CS Software Engineering Code of Ethics has eight principles:
# Public, Client and Employer, Product, Judgement, Management, Profession,
# Colleagues, Self. Two are decisive for students:
#
# - **Product** — release only software you believe is safe and meets standards.
#   Shipping known-broken authentication because the deadline is near is an
#   ethical failure, not a scheduling one.
# - **Public** — accept responsibility for the public interest. Data you collect
#   about students is other people's lives; "we logged everything because it was
#   easier" is an ethical decision you are making on their behalf.

# %% [markdown]
# ## 5. Real-World Examples
#
# **Example A — Healthcare appointment system (safety-adjacent).** A regional
# clinic replaces paper booking. Requirements are unusually stable (bookings,
# cancellations, reminders) but *regulatory* constraints dominate: audit trails,
# data retention, access control. The V-model fits, because every requirement
# needs a matching acceptance test that an auditor can read.
#
# **Example B — Course-registration portal in a university.** Requirements
# change every semester as policies change. Waterfall would freeze a policy set
# that is invalid by launch. Iterative delivery with a two-week cadence lets
# policy changes flow into the next increment.
#
# **Example C — Internal support-tooling team.** Work arrives as a stream of
# small tickets, not as projects. Kanban with WIP limits keeps cycle time low;
# sprint commitments would mostly create failure theatre.
#
# **Example D — Payment reconciliation service.** Money movement demands
# idempotency, auditability and exactly-once *effects* (Modules 10–11). The
# non-functional requirements are the design; "functional" is the easy part.
#
# **Example E — A student project that "works on my machine".** Usually a missing
# environment specification: no pinned dependencies, no seed data, absolute
# paths. The fix is engineering hygiene (`requirements.txt`, `.env.example`,
# container), which is why Module 13 requires containerisation.

# %% [markdown]
# ## 6. Diagrams and Visualizations
#
# The SDLC as a decision graph. Mermaid renders on GitHub and on the course
# website; the heading below is the canonical source that `diagrams/` reuses.
#
# ```mermaid
# flowchart TD
#     A[Business need] --> B[Feasibility study]
#     B -->|not viable| Z[Stop / re-scope]
#     B -->|viable| C[Requirements]
#     C --> D[Design]
#     D --> E[Implementation]
#     E --> F[Verification & validation]
#     F -->|defects| E
#     F -->|accepted| G[Deployment]
#     G --> H[Operation & maintenance]
#     H -->|new requirements| C
#     H -->|retire| I[Decommissioning]
# ```
#
# The same lifecycle drawn as a Python data structure, so later cells can reason
# about it programmatically.

# %%
# A tiny in-memory model of the lifecycle: phase -> (typical effort share, rework destination)
# Effort shares are a *teaching approximation* of published industry ranges, not a
# measurement of your project. They vary by domain and by lifecycle model.
SDLC = {
    "requirements":   {"share": 0.10, "rework_to": "requirements"},
    "design":         {"share": 0.15, "rework_to": "requirements"},
    "implementation": {"share": 0.35, "rework_to": "design"},
    "verification":   {"share": 0.25, "rework_to": "implementation"},
    "deployment":     {"share": 0.05, "rework_to": "verification"},
    "maintenance":    {"share": 0.10, "rework_to": "requirements"},
}

total = sum(p["share"] for p in SDLC.values())
print(f"Shares sum to {total:.2f} (must be 1.00)")
for phase, meta in SDLC.items():
    bar = "#" * int(meta["share"] * 80)
    print(f"{phase:<16} {meta['share']:>5.0%} {bar}")

# %% [markdown]
# **Expected output**
#
# ```text
# Shares sum to 1.00 (must be 1.00)
# requirements       10% ########
# design             15% ############
# implementation     35% ############################
# verification       25% ####################
# deployment          5% ####
# maintenance        10% ########
# ```
#
# Two things to notice: (1) construction is only about a third of the effort, and
# (2) these numbers describe *initial delivery*. Over a ten-year life the
# maintenance row dominates everything above it.

# %% [markdown]
# ### 6.1 The cost of discovering a defect late
#
# The classic "1:10:100" rule: a defect found in requirements costs 1 unit to
# fix, in design 10, in production 100 (Barry Boehm's data, popularised by IBM's
# Systems Sciences Institute). The exact multipliers are domain-specific and
# frequently misquoted; the *super-linear growth* is the durable finding.

# %%
import matplotlib.pyplot as plt

phases = ["Requirements", "Design", "Code", "Test", "Production"]
# Relative repair cost, indexed to 1 at requirements (teaching figures).
cost = [1, 5, 10, 20, 100]

fig, ax = plt.subplots(figsize=(7, 4))
bars = ax.bar(phases, cost, color=["#2a6f97", "#2a6f97", "#468faf", "#61a5c2", "#a4161a"])
ax.set_yscale("log")
ax.set_ylabel("Relative repair cost (log scale)")
ax.set_title("Defect repair cost grows super-linearly with detection delay")
for b, c in zip(bars, cost):
    ax.text(b.get_x() + b.get_width() / 2, c * 1.15, f"{c}x", ha="center", fontsize=9)
ax.set_ylim(0.8, 200)
plt.tight_layout()
plt.show()

# %% [markdown]
# **Expected output:** one bar chart with an *exponential* profile — the y-axis is
# logarithmic, so the bars rise by equal visual steps. Read it as: *early
# verification is the cheapest performance improvement available to any team.*
# This single chart is the economic argument for code review, TDD (Module 6) and
# short iterations.

# %% [markdown]
# ### 6.2 Waterfall vs iterative delivery as a function of time
#
# A waterfall project delivers value once, at the end. An iterative project
# delivers a fraction of the value every iteration — and can stop early with
# something useful.

# %%
import numpy as np

months = np.arange(1, 13)
waterfall_cum = np.where(months >= 11, 1.0, 0.0)          # all value at month 11
iterative_cum = np.clip(months / 12, 0, 1) * 0.92         # 92% of value, spread evenly

fig, ax = plt.subplots(figsize=(7, 4))
ax.step(months, waterfall_cum, where="post", label="Waterfall (big-bang release)", lw=2)
ax.plot(months, iterative_cum, label="Iterative delivery (12 increments)", lw=2)
ax.fill_between(months, waterfall_cum, iterative_cum, alpha=0.15, color="tab:green",
                label="Value delivered earlier")
ax.set_xlabel("Month")
ax.set_ylabel("Cumulative value delivered (fraction)")
ax.set_title("Same scope, different value curves")
ax.legend(loc="upper left", fontsize=9)
ax.set_ylim(0, 1.08)
plt.tight_layout()
plt.show()

# %% [markdown]
# **Expected output:** a staircase that jumps at month 11 versus a straight line.
# The shaded area is *option value*: the right to stop, re-scope or pivot while
# money is still unspent. Note the iterative curve is slightly below 1.0 at the
# end — that is deliberate honesty. Iteration costs a little (integration
# overhead, refactoring between increments); you trade a few percent of
# efficiency for a large reduction in risk.

# %% [markdown]
# ### 6.3 Process-model selection as a decision table

# %%
import pandas as pd

decisions = pd.DataFrame(
    [
        ["Requirements stable & knowable", "Waterfall / V-model", "Fixed-scope contract, certified domain"],
        ["High technical uncertainty", "Spiral / risk-driven spikes", "Novel algorithm, new platform"],
        ["Requirements change every few weeks", "Iterative / Scrum", "Product with active users"],
        ["Continuous stream of small work", "Kanban", "Support, platform, ops"],
        ["Build team also runs the service", "DevOps + any of the above", "SaaS, internal platform"],
    ],
    columns=["Situation", "Best-fit model", "Typical example"],
)
decisions.style.hide(axis="index") if hasattr(decisions.style, "hide") else decisions

# %% [markdown]
# **Expected output:** a five-row table. If your renderer does not support
# `Styler`, the cell still prints the DataFrame repr — either is fine.

# %% [markdown]
# ## 7. Python Code Examples
#
# ### 7.1 A requirement-quality linter
#
# Requirements fail in predictable ways. The function below detects the three
# most common *lexical* defects: unquantified adjectives, missing actors, and
# vague quantifiers. It is a heuristic — a real review is still required — but it
# catches more than most manual checklists.

# %%
import re
from dataclasses import dataclass, field

VAGUE_TERMS = {
    "fast", "quick", "quickly", "user-friendly", "efficient", "robust", "flexible",
    "appropriate", "adequate", "several", "various", "some", "many", "few",
    "etc", "and so on", "as needed", "if possible", "state-of-the-art",
    "seamless", "modern", "easy", "simple", "minimal", "reasonable",
}
MODALS = {"should", "may", "might", "could", "would"}   # ambiguous obligation
SHALL = re.compile(r"\b(shall|must)\b", re.IGNORECASE)


@dataclass
class RequirementReport:
    text: str
    problems: list[str] = field(default_factory=list)

    @property
    def ok(self) -> bool:
        return not self.problems


def lint_requirement(text: str) -> RequirementReport:
    """Return the lexical defects found in a single requirement statement."""
    rep = RequirementReport(text=text)
    words = re.findall(r"[a-z][a-z\- ]*", text.lower())

    hits = sorted({t for t in VAGUE_TERMS if re.search(rf"\b{re.escape(t)}\b", text.lower())})
    if hits:
        rep.problems.append(f"vague/unquantified terms: {', '.join(hits)}")

    if not SHALL.search(text):
        rep.problems.append("no binding keyword ('shall'/'must'): is this a goal or a requirement?")

    modals = sorted({m for m in MODALS if re.search(rf"\b{m}\b", text.lower())})
    if modals:
        rep.problems.append(f"ambiguous modal verbs: {', '.join(modals)}")

    # A testable NFR usually carries a number, a unit and a measurement window.
    if not re.search(r"\d", text):
        rep.problems.append("contains no number: probably not verifiable as stated")

    if len(text.split()) > 40:
        rep.problems.append("longer than 40 words: split into atomic requirements")

    return rep


samples = [
    "The system must be fast.",
    "The portal shall let a student enrol in at most 6 courses per semester.",
    "Reports should load quickly for the administrator.",
    "The API must return search results within 300 ms at the 95th percentile "
    "for a catalogue of 100,000 courses.",
    "The UI must be user-friendly and modern.",
]

for s in samples:
    r = lint_requirement(s)
    status = "OK  " if r.ok else "FAIL"
    print(f"[{status}] {s}")
    for p in r.problems:
        print(f"        - {p}")

# %% [markdown]
# **Expected output**
#
# ```text
# [FAIL] The system must be fast.
#         - vague/unquantified terms: fast
#         - contains no number: probably not verifiable as stated
# [OK  ] The portal shall let a student enrol in at most 6 courses per semester.
# [FAIL] Reports should load quickly for the administrator.
#         - vague/unquantified terms: quickly
#         - no binding keyword ('shall'/'must'): is this a goal or a requirement?
#         - ambiguous modal verbs: should
#         - contains no number: probably not verifiable as stated
# [OK  ] The API must return search results within 300 ms at the 95th percentile for a catalogue of 100,000 courses.
# [FAIL] The UI must be user-friendly and modern.
#         - vague/unquantified terms: modern, user-friendly
#         - contains no number: probably not verifiable as stated
# ```
#
# Only two of five statements survive. That ratio is realistic for a first draft
# of a requirements document — which is exactly why a linter is worth writing.

# %% [markdown]
# ### 7.2 Line-by-line: what the linter is actually doing
#
# 1. `VAGUE_TERMS` is a **lexicon**, not a semantic model. It encodes the words
#    that reviewers consistently flag. This is a defensible engineering choice:
#    a small, explainable rule set beats an unexplainable classifier in a
#    document review meeting.
# 2. `SHALL` uses `\b...\b` word boundaries so "marshall" does not match. The
#    distinction between `shall` (binding) and `should` (advisory) comes from
#    IEEE 830 / ISO 29148 and is used in contract law, not just style guides.
# 3. The digit test is a **proxy**: "verifiable" almost always requires a number
#    and a unit. The proxy can produce false positives (e.g. "the system shall
#    support UTF-8"), which is why the report is advisory.
# 4. `dataclass` with `field(default_factory=list)` — never `= []` as a default;
#    mutable defaults are shared across instances and are a classic Python bug.
# 5. `@property ok` turns a derived value into an attribute without storing it,
#    so it can never disagree with `problems`.
#
# ### 7.3 Technical debt as compound interest

# %%
def debt_curve(principal_hours: float, new_debt_per_month: float,
               interest_rate: float, months: int) -> list[float]:
    """Model accumulated rework cost of unmanaged technical debt.

    principal_hours : existing debt, expressed in hours of rework
    new_debt_per_month : hours of new debt added each month
    interest_rate : monthly rate at which debt slows future work (0.02 = +2%/month)
    """
    total = principal_hours
    history = []
    for _ in range(months):
        # Debt grows by interest, then new debt is added.
        total = total * (1 + interest_rate) + new_debt_per_month
        history.append(total)
    return history


for rate in (0.0, 0.02, 0.05):
    curve = debt_curve(principal_hours=40, new_debt_per_month=2, interest_rate=rate, months=24)
    print(f"interest {rate:>4.0%}/month -> month 24 debt: {curve[-1]:7.0f} hours "
          f"({curve[-1] / 40:.1f}x the original)")

# %% [markdown]
# **Expected output**
#
# ```text
# interest   0%/month -> month 24 debt:  88 hours (2.2x the original)
# interest   2%/month -> month 24 debt: 125 hours (3.1x the original)
# interest   5%/month -> month 24 debt: 218 hours (5.5x the original)
# ```
#
# Even at 0 % interest, *adding* debt doubles it in two years. At 5 % monthly —
# plausible when every new feature must work around a broken abstraction — the
# backlog of rework grows almost five-fold. This is why "we'll clean it up later"
# so rarely happens: later, the cleanup is unaffordable.
#
# ### 7.4 Sprint forecasting with a distribution, not a number
#
# Single-point velocity estimates are the most common planning error. Model
# velocity as a distribution and report a range.

# %%
import numpy as np

rng = np.random.default_rng(seed=42)

# Historical velocity (story points completed per 2-week sprint), 12 sprints.
history = np.array([21, 18, 24, 19, 22, 25, 20, 23, 17, 21, 24, 22])
mu, sigma = history.mean(), history.std(ddof=1)
print(f"historical mean = {mu:.1f}, sample std-dev = {sigma:.1f} points/sprint")

backlog = 180  # story points remaining

sims = 20_000
# Lognormal-ish: clip normal at a floor so we never simulate negative velocity.
velocity = np.clip(rng.normal(mu, sigma, size=(sims, 12)), 5, None)
cum = np.cumsum(velocity, axis=1)
sprints_needed = (cum >= backlog).argmax(axis=1) + 1
sprints_needed[(cum < backlog).all(axis=1)] = 13  # not finished within horizon

for p in (50, 75, 85, 95):
    print(f"P{p:<2} completion: {int(np.percentile(sprints_needed, p))} sprints "
          f"(~{int(np.percentile(sprints_needed, p)) * 2} weeks)")

# %% [markdown]
# **Expected output** (your numbers will match exactly — the generator is seeded)
#
# ```text
# historical mean = 21.3, sample std-dev = 2.5 points/sprint
# P50 completion: 9 sprints (~18 weeks)
# P75 completion: 9 sprints (~18 weeks)
# P85 completion: 9 sprints (~18 weeks)
# P95 completion: 10 sprints (~20 weeks)
# ```
#
# The lesson is in the *tails*: P50 through P85 are all 9 sprints, so 9 is a
# genuinely safe lower bound here, while P95 is 10. Note how narrow this band is
# *because* the standard deviation (2.5) is small relative to the mean (21.3).
# Feed this model a team whose velocity swings between 8 and 34 and the P95 will
# move several sprints away from the P50 — and that gap, not the mean, is what a
# credible commitment must quote. Uncertainty does not disappear because you
# refuse to model it.

# %% [markdown]
# ## 8. Expected Outputs — What "Correct" Looks Like
#
# | Cell | Artifact | Verification |
# |---|---|---|
# | 6.0 SDLC shares | text table | shares sum to 1.00; six phases |
# | 6.1 defect cost | bar chart, log y-axis | five bars, monotone increasing |
# | 6.2 value curves | step + line plot | waterfall jumps at month 11 |
# | 6.3 decision table | DataFrame | five rows |
# | 7.1 linter | text report | 2 OK / 3 FAIL |
# | 7.3 debt curve | three debt totals | strictly increasing with interest |
# | 7.4 forecast | four percentiles | P50 ≤ P95 |
#
# Any deviation means your environment differs (older NumPy/Matplotlib) rather
# than that the logic is wrong — except for 7.4, where a different percentile
# ordering would indicate a real bug in the simulation.

# %% [markdown]
# ## 9. Step-by-Step Practical Exercise: A Mini Requirements Study
#
# **Scenario.** The Department of Computer Science wants a *Lab Seat Booking*
# system: students reserve a seat in a specific lab for a specific slot; lab
# managers block slots for maintenance; the department needs weekly utilisation
# reports.
#
# **Step 1 — Stakeholder inventory.** List every party who can say no.
#
# **Step 2 — Problem statement (one paragraph).** Written from the *problem*
# side, not the solution side: "Students currently queue physically; 30 % of
# seats go unused while students are turned away because availability is not
# visible."
#
# **Step 3 — Functional requirements.** Number them `FR-01`, `FR-02`, ...
#
# **Step 4 — Non-functional requirements.** Number them `NFR-01`, ... Each must
# name a metric, a target and a measurement.
#
# **Step 5 — Lint every statement** with `lint_requirement` from Section 7.1 and
# fix what it flags.
#
# **Step 6 — Feasibility table.** Five rows (technical / economic / operational /
# schedule / legal), each with a verdict and a reason.
#
# **Step 7 — Risk register.** At least five risks with likelihood, impact, and a
# mitigation.
#
# The cell below scaffolds steps 3–5 so you can check your draft mechanically.

# %%
draft = [
    ("FR-01", "A student shall reserve at most one seat per time slot."),
    ("FR-02", "A student shall cancel a reservation up to 30 minutes before the slot starts."),
    ("FR-03", "A lab manager shall block any slot for maintenance with a mandatory reason."),
    ("NFR-01", "The seat-map page must render within 800 ms at the 95th percentile for 200 concurrent users."),
    ("NFR-02", "The system must be secure."),
    ("NFR-03", "Weekly utilisation reports shall be generated within 10 seconds for 50,000 reservations."),
]

print(f"{'ID':<8}{'status':<8}statement")
print("-" * 78)
fails = 0
for rid, text in draft:
    rep = lint_requirement(text)
    fails += 0 if rep.ok else 1
    print(f"{rid:<8}{'OK' if rep.ok else 'REVIEW':<8}{text[:58]}")
    for p in rep.problems:
        print(f"{'':<16}! {p}")
print("-" * 78)
print(f"{len(draft) - fails}/{len(draft)} statements pass the lint. Fix the rest before review.")

# %% [markdown]
# **Expected output.** Three statements are flagged: `FR-01` and `FR-03` because
# they contain no digit, and `NFR-02` because "secure" is unquantified. `FR-02`
# and the two measured NFRs pass.
#
# Note the **false positive** on `FR-01` and `FR-03`: "at most one seat" and
# "with a mandatory reason" are perfectly verifiable, but the heuristic only
# looks for digits. That is the honest limitation of a lexical linter, and it is
# why the tool is advisory. You have three legitimate responses: add a digit
# ("exactly one seat"), add a numeric word list to the lexicon, or accept the
# finding with a reviewer's note. Recognising *which* findings are false
# positives is the skill; a linter that is never wrong would be a theorem prover.
#
# `NFR-02` ("must be secure") is the real defect. The remediation is not to
# delete it but to decompose it:
# "All authenticated endpoints must reject requests without a valid session token
# (401) and must enforce role-based authorisation (403); passwords must be hashed
# with a memory-hard KDF; no secret may appear in client-side code."
#
# That single example is the whole point of the module: **an NFR is a design
# constraint expressed as a test.**

# %% [markdown]
# ## 10. Common Errors and Troubleshooting
#
# | Symptom | Root cause | Fix |
# |---|---|---|
# | "My plan is always late" | single-point estimate treated as a commitment | estimate ranges; report P85; track cycle time |
# | "Requirements keep changing, so planning is pointless" | plan valued over feedback | shorten increments; make change cheap, not forbidden |
# | "We have no documentation and nobody knows why the code is like this" | no decision records | ADRs per significant decision (Module 9) |
# | "Refactoring is never scheduled" | debt invisible | maintain a debt register with hours and interest |
# | "Agile means no design" | misunderstanding of the manifesto | design still happens; it is *continuous and reversible* |
# | `NameError: name 'pd' is not defined` | forgot `import pandas as pd` | each cell is not a fresh file; imports persist per kernel — re-run the import cell |
# | `ModuleNotFoundError: No module named 'numpy'` | wrong interpreter selected | select the kernel created from `.venv` |
# | Plot does not appear | `plt.show()` missing / non-interactive backend | add `plt.show()`; in scripts use `matplotlib.use("Agg")` and `savefig` |
# | `RuntimeWarning: invalid value encountered` | log scale with a zero value | use `ax.set_ylim(low, high)` with `low > 0` |
#
# ### Debugging discipline (applies to all 13 modules)
#
# 1. **Read the whole traceback**, bottom-up. The last line names the error; the
#    lines above name *your* code that caused it.
# 2. **Reproduce minimally.** Delete code until the error disappears, then add
#    back the last piece.
# 3. **Change one variable at a time.** Two simultaneous changes let you learn
#    nothing.
# 4. **State the expected value before you print it.** If you cannot state it,
#    you do not yet understand the code.

# %% [markdown]
# ## 11. Best Practices
#
# **Requirements**
# - One requirement per sentence; one test per requirement.
# - Every NFR carries number + unit + measurement window + percentile.
# - Keep a traceability matrix: requirement → design element → test.
#
# **Process**
# - Choose the lifecycle from *uncertainty and change rate*, not from fashion.
# - Timebox everything; a timebox that is never met is not a timebox.
# - Make the Definition of Done explicit and include non-code items (docs, tests, observability).
#
# **Project management**
# - Track *cycle time* and *WIP*; velocity is a trailing indicator, WIP is a lever.
# - Never trade quality silently. If scope must shrink, shrink scope.
#
# **Documentation**
# - Document decisions and their rejected alternatives, not the obvious.
# - Put run instructions in the repository root; if they are stale, they are worse than absent.
#
# **Ethics and security**
# - Minimise personal data at collection time; you cannot leak what you never stored.
# - Never commit secrets; use environment variables and `.env.example`.
# - Write the security requirement before the feature, not after the incident.

# %% [markdown]
# ## 12. Summary and Key Takeaways
#
# - Software engineering manages **essential complexity** through systematic
#   process, design and measurement; tooling only addresses accidental complexity.
# - A **program** solves a problem; a **product** is supported and evolves; a
#   **system** integrates products. Cost lives in change, not construction.
# - **Quality** is a set of eight ISO 25010 characteristics that trade against
#   each other; each must become a measurable NFR to be meaningful.
# - Lifecycle models are **risk-management choices**: Waterfall when requirements
#   are stable, V-model when verification must mirror specification, iterative
#   when requirements move, Spiral when technical risk dominates, Kanban when work
#   arrives as a stream, DevOps when the builders also run the service.
# - **Scrum** optimises cadence and commitment; **Kanban** optimises flow.
# - Requirements are only requirements when **verifiable**; the linter in §7.1
#   catches the most common lexical defects in seconds.
# - **Technical debt** compounds. It is manageable when visible and deliberate,
#   and destructive when invisible.
# - **Ethics** is part of engineering: shipping known-unsafe software is a
#   professional failure, not a scheduling compromise.

# %% [markdown]
# ## 13. Multiple-Choice Questions
#
# *Answers and explanations are in `quizzes/SE01_quiz_answers.md` — attempt all
# questions before reading them.*
#
# **Q1.** Which statement best distinguishes a *program* from a *software product*?
# A. A product is written in a compiled language.
# B. A product includes documentation, support, installation and evolution over time.
# C. A program has no users.
# D. A product never contains bugs.
#
# **Q2.** In the V-model, which activity is paired with *requirements analysis*?
# A. Unit testing  B. Integration testing  C. System testing  D. Acceptance testing
#
# **Q3.** The primary purpose of the Spiral model's risk-analysis quadrant is to:
# A. produce documentation faster
# B. decide whether continuing the project is justified, before spending on construction
# C. replace testing
# D. guarantee on-time delivery
#
# **Q4.** Which is the best-formed non-functional requirement?
# A. "The system must be highly available."
# B. "The system should be fast."
# C. "The API must respond within 200 ms at p95 for 1,000 requests/second over a 24-hour window."
# D. "The UI must look professional."
#
# **Q5.** Kanban's central control mechanism is:
# A. sprint retrospectives  B. WIP limits  C. story-point burn-down  D. daily stand-ups
#
# **Q6.** According to ISO/IEC 25010, "maintainability" is a:
# A. process metric  B. product quality characteristic  C. project role  D. testing technique
#
# **Q7.** Technical debt is *most* dangerous when it is:
# A. deliberate and documented  B. small and local  C. invisible and compounding  D. repaid every sprint
#
# **Q8.** A team receives small operational requests continuously with unpredictable size. The best-fit process is:
# A. Waterfall  B. V-model  C. Kanban with WIP limits  D. Spiral
#
# **Q9.** Which SDLC artifact best preserves the *reasoning* behind an architectural choice?
# A. test report  B. Architecture Decision Record  C. sprint burn-down  D. class diagram
#
# **Q10.** A developer ships a login feature they know has a bypass because the release is tomorrow. Per the ACM/IEEE-CS Code of Ethics, this most directly violates the principle of:
# A. Self  B. Colleagues  C. Product  D. Management

# %% [markdown]
# ## 14. Short-Answer Questions
#
# 1. Explain, with an example from university systems, the difference between
#    essential and accidental complexity. (≈120 words)
# 2. Why does the V-model pair *module design* with *unit testing*? What does
#    that pairing force a designer to do?
# 3. A stakeholder says "make it secure". Rewrite this as three testable
#    non-functional requirements, each with a metric.
# 4. Give one situation in which Waterfall is the *better* choice, and justify it
#    on risk grounds rather than on tradition.
# 5. Distinguish *iterative* from *incremental* development, then show how a
#    12-week course project could be both.

# %% [markdown]
# ## 15. Scenario-Based Questions
#
# **S1.** A hospital wants a medication-reminder system. Requirements are stable,
# but regulatory audit requires a test artefact for every stated requirement and a
# documented risk analysis. Which lifecycle model(s) would you propose, and what
# artefacts would you commit to producing?
#
# **S2.** Your team inherited a 90,000-line Django application with no tests, no
# documentation, and a 12-day release cadence. A feature request arrives that
# touches authentication. Describe the first two weeks of work, in order, and
# justify each step by the risk it retires.
#
# **S3.** A startup's product owner wants to add five features in the next sprint;
# the team's historical velocity supports two. Enumerate three options and state
# the consequence of each, then recommend one.
#
# **S4.** A student team's project passes its demo but fails in the marker's
# environment. Diagnose the likely engineering failures (at least four) and
# propose a checklist that would have prevented each.
#
# **S5.** You are asked to log every keystroke in a student portal "to improve UX".
# Analyse this request against the ACM/IEEE-CS Code of Ethics and data-minimisation
# principles, and propose an alternative that meets the stated goal.

# %% [markdown]
# ## 16. Programming Exercises
#
# **P1 (basic).** Extend `lint_requirement` with a check for *compound*
# requirements: a statement joined by "and" that describes two different
# behaviours (e.g. "shall create and delete accounts"). Test it on five
# statements of your own.
#
# **P2 (intermediate).** Build `estimate(history, backlog, confidence=0.85)` using
# the Monte Carlo approach of §7.4, but return a dataclass with `p50`, `p85`,
# `p95` and a warning when the sample size is below 5 sprints. Include a docstring
# stating the assumptions.
#
# **P3 (advanced).** Write `debt_register` as a small module with functions to
# add, resolve and total debt items (each with `id`, `hours`, `interest_rate`,
# `opened`, `description`). Persist to JSON. Provide a `report()` that ranks items
# by *projected annual cost* and prints a repayment plan for a fixed monthly
# budget, greedy by cost-per-hour saved. Include at least six unit tests using
# `pytest` (Module 6 shows the syntax).

# %% [markdown]
# ## 17. Assignment
#
# **Assignment SE01 — Requirements and Feasibility Package (100 marks)**
#
# Choose one student-relevant system: lab seat booking, hostel allocation, mess
# menu planning, exam-seating allocation, or a peer-tutoring marketplace.
#
# Deliver a single PDF/Markdown report containing:
#
# | Section | Content | Marks |
# |---|---|---|
# | A | Problem statement (≤200 words) + stakeholder table with interests and influence | 15 |
# | B | 12–15 functional requirements, numbered, atomic, prioritised (MoSCoW) | 20 |
# | C | 8–10 non-functional requirements across ≥4 FURPS+ categories, each with metric + target + measurement method | 20 |
# | D | Linter evidence: your statements plus the linter's verdict, before and after fixing | 10 |
# | E | Feasibility table (5 dimensions) with verdicts and reasoning | 15 |
# | F | Risk register: ≥6 risks with likelihood, impact, mitigation, owner | 10 |
# | G | Process recommendation: lifecycle model + cadence + Definition of Done, justified against Sections 4.6–4.11 | 10 |
#
# **Rubric highlights:** requirements that cannot be tested score zero in
# sections B and C regardless of how sensible they sound. Marks in G depend on
# *justification against the project's uncertainty profile*, not on naming a
# fashionable model.

# %% [markdown]
# ## 18. Further Reading and References
#
# All references below are real, publicly documented works. Read the sections
# named; you are not expected to read whole textbooks.
#
# **Books**
# - Sommerville, I. *Software Engineering*, 10th ed., Pearson, 2015. Ch. 1–3
#   (introduction, process models, agile); Ch. 4 (requirements).
# - Pressman, R. & Maxim, B. *Software Engineering: A Practitioner's Approach*,
#   9th ed., McGraw-Hill, 2019. Ch. 1–4, Ch. 8 (requirements).
# - Brooks, F. P. *The Mythical Man-Month*, Anniversary ed., Addison-Wesley, 1995.
# - Brooks, F. P. "No Silver Bullet — Essence and Accident in Software
#   Engineering", *IEEE Computer*, 20(4), 1987.
# - Beck, K. et al. *Manifesto for Agile Software Development*, 2001 —
#   <https://agilemanifesto.org/>
# - Forsgren, N., Humble, J., Kim, G. *Accelerate*, IT Revolution Press, 2018
#   (DORA metrics).
#
# **Standards**
# - ISO/IEC 25010:2011 — Systems and software Quality Requirements and Evaluation
#   (SQuaRE) — Quality models.
# - ISO/IEC/IEEE 29148:2018 — Requirements engineering.
# - ISO/IEC/IEEE 24765:2017 — Systems and software engineering vocabulary.
# - ISO/IEC 14764:2006 — Software maintenance.
#
# **Online**
# - Scrum Guide (Ken Schwaber & Jeff Sutherland) — <https://scrumguides.org/>
# - ACM/IEEE-CS Software Engineering Code of Ethics and Professional Practice —
#   <https://ethics.acm.org/code-of-ethics/software-engineering-code/>
# - Google SRE Book (free) — <https://sre.google/sre-book/table-of-contents/>
#
# **Next:** `SE02_OOP_and_Design_Principles.ipynb` — how to structure the code
# that these processes produce.
