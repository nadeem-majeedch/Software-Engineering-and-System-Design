# %% [markdown]
# # SE06 — Software Testing and Quality Assurance
#
# **Software Engineering and System Design · Module 6 of 13 · 10 study hours**
#
# ---
#
# Testing is the only engineering activity whose entire purpose is to **find out
# that you were wrong**. Everything else in this course produces artifacts that
# feel correct; a test produces evidence.
#
# Two ideas organise this module:
#
# 1. **Dijkstra's law** — "program testing can be used to show the presence of
#    bugs, but never to show their absence." Tests raise confidence; they do not
#    prove correctness. Anyone who says "it passed all tests, so it is correct" has
#    misunderstood the tool.
# 2. **Myers' economics** — the goal of testing is to find defects, so a test that
#    finds nothing has produced *no* value. This inverts the intuition that a green
#    suite is the goal: a green suite is the *absence of information*.
#
# This module is deliberately practical. You will write real `pytest` suites, plant
# real defects, watch tests catch them, and measure coverage honestly — including
# where coverage lies to you.

# %% [markdown]
# ## 1. Introduction
#
# Testing is where the course's claims become checkable. This module separates the
# levels (unit, integration, contract, end-to-end), the test doubles (stub, fake,
# spy, mock) and the metrics (coverage and its well-known limits), and it treats a
# test suite as a design artefact rather than a chore performed after the code.
#
# The code sections build the same feature three ways so you can see what each kind
# of test actually catches, and where a green suite still hides a defect.
#
# ## 2. Learning Objectives
#
# | # | Objective | Bloom's level |
# |---|---|---|
# | LO6.1 | Distinguish verification from validation, and static from dynamic testing. | Understand |
# | LO6.2 | Apply black-box techniques (equivalence partitioning, boundary values, decision tables) to derive tests from a specification. | Apply |
# | LO6.3 | Write unit, integration and acceptance tests in `pytest` with fixtures and parametrisation. | Apply |
# | LO6.4 | Use test doubles (stub, mock, fake, spy) appropriately and explain the difference. | Apply / Analyse |
# | LO6.5 | Practise TDD and explain the red–green–refactor cycle. | Apply |
# | LO6.6 | Measure coverage and identify the specific ways it misleads. | Analyse |
# | LO6.7 | Choose a test pyramid appropriate to a system and justify it. | Evaluate |

# %% [markdown]
# ## 3. Prerequisites
#
# - Modules 2–3 (classes, dependency injection — you cannot mock what you cannot inject).
# - `pytest` from `requirements.txt`. Run cells top-to-bottom.
# - The notebook writes small test files into a temporary directory, so it works
#   from a fresh kernel without polluting the repository.

# %% [markdown]
# ## 4. Detailed Conceptual Explanations
#
# ### 4.1 Verification vs validation
#
# - **Verification** — "are we building the product **right**?" Does the code meet
#   the specification? (reviews, unit tests, static analysis)
# - **Validation** — "are we building the **right product**?" Does the specification
#   meet the user's need? (acceptance tests, UAT, prototypes)
#
# A system can be perfectly verified against a wrong specification. That is why
# Module 1's requirement linter matters: validation failures cannot be fixed by
# better testing.
#
# ### 4.2 Static vs dynamic
#
# | Static (no execution) | Dynamic (execution) |
# |---|---|
# | code review, walkthrough, inspection | unit, integration, system, acceptance |
# | type checking, linters, complexity metrics | performance, security, exploratory |
# | formal verification | fuzzing, property-based testing |
#
# Static techniques find *different* defects (design flaws, unreachable code,
# naming) and are cheaper per defect. Skipping review because "we have tests" is a
# false economy.
#
# ### 4.3 The seven testing principles (ISTQB)
#
# 1. Testing shows the presence of defects, not their absence.
# 2. Exhaustive testing is impossible — use risk to choose.
# 3. Early testing saves money (Module 1's 1:10:100 curve).
# 4. Defects cluster (Pareto: ~80 % in ~20 % of modules).
# 5. Tests wear out (the pesticide paradox) — keep adding/adjusting.
# 6. Testing is context dependent.
# 7. Absence-of-errors fallacy — a bug-free system that does not meet needs is a failure.
#
# ### 4.4 Levels of testing
#
# | Level | Scope | Speed | Owner | Example |
# |---|---|---|---|---|
# | Unit | one function/class, no I/O | ms | developer | `test_grade_bands` |
# | Integration | two+ components, real boundaries | 10s ms | developer | repository + SQLite |
# | System | whole system, one environment | seconds | QA | API end-to-end |
# | Acceptance | business scenarios | minutes | user/QA | "student enrols and sees the course" |
#
# **The test pyramid** (Cohn): many fast unit tests, fewer integration, very few
# end-to-end. The **anti-pattern** is the "ice-cream cone": mostly manual/E2E
# tests, which are slow, flaky, and give late feedback.
#
# ### 4.5 Types of testing you must be able to name
#
# | Type | Question |
# |---|---|
# | Smoke | does it start at all? |
# | Sanity | is this specific fix working? |
# | Regression | did we break something that worked? |
# | Functional | does it do the specified behaviour? |
# | Non-functional | performance, security, usability, reliability |
# | Performance/load/stress | behaviour under expected/peak/beyond-peak load |
# | Security | can an unauthorised actor do something they should not? |
# | Exploratory | learning while testing, no script |
# | Acceptance (UAT) | does the customer accept it? |
#
# **Smoke vs sanity:** smoke is shallow and broad ("does the app boot, can I log
# in"), sanity is narrow and deep ("does the fix for bug #412 actually work").
#
# ### 4.6 Black-box design techniques
#
# **Equivalence partitioning.** Divide inputs into classes where the program should
# behave identically; test one value per class. For `0 ≤ marks ≤ 100`: classes are
# `< 0`, `0..100`, `> 100` — three tests, not two hundred.
#
# **Boundary-value analysis.** Defects cluster at boundaries; test `-1, 0, 1` and
# `99, 100, 101`. This is the single highest-yield technique per minute spent.
#
# **Decision tables.** Enumerate condition combinations and expected actions. For
# `enrol()` with conditions (prerequisites met, seats available, not already
# enrolled, within credit limit) you get 2⁴ = 16 rules, most of which collapse.
#
# **State transition testing.** Cover every state and every legal transition, plus
# a sample of illegal ones. Module 5's state machine becomes the test list.
#
# **Pairwise/combinatorial.** When there are many independent parameters, cover all
# pairs rather than all combinations (n² instead of 2ⁿ).
#
# ### 4.7 White-box techniques
#
# - **Statement coverage** — every line executed.
# - **Branch/decision coverage** — every branch taken both ways. Stronger, and the
#   usual practical target (80 % branch is a reasonable floor for domain code).
# - **Path coverage** — every path; combinatorial explosion, rarely achievable.
# - **MC/DC** — modified condition/decision coverage; required in avionics (DO-178C).
#
# **Coverage is a lower bound on tested code, never an upper bound on quality.**
# Section 7.6 shows 100 % coverage with zero assertions passing.
#
# ### 4.8 TDD and BDD
#
# **TDD cycle (Beck):** red → green → refactor. Write a failing test for the next
# smallest behaviour, make it pass with the simplest code, then refactor with the
# test as a safety net. Benefits: tests are always runnable, design is pulled by
# usage, and debugging sessions are short. Costs: discipline, and a learning curve
# where beginners write tests that mirror implementation.
#
# **BDD (Dan North):** express behaviour in `Given/When/Then` so business
# stakeholders can read it. `pytest-bdd` implements Gherkin; for most student
# projects a well-named test function using Given/When/Then *comments* is enough
# and adds no dependency.
#
# ### 4.9 Test doubles
#
# | Double | What it does | When |
# |---|---|---|
# | **Dummy** | fills a parameter, never used | constructor noise |
# | **Stub** | returns canned answers | control inputs (e.g. repository returns a student) |
# | **Spy** | stub that records calls | verify a side effect happened |
# | **Mock** | spy with expectations set up-front | interaction testing |
# | **Fake** | working lightweight implementation | in-memory repository, SQLite, fake clock |
#
# **Prefer fakes to mocks.** A fake tests behaviour; a mock tests *implementation
# structure* and breaks on every refactor. Use mocks for boundaries you cannot fake
# (third-party SDK) and for asserting "we did not send the email".
#
# ### 4.10 Coverage, mutation testing, and the limits of each
#
# Coverage says "this line ran". It does not say "an assertion would fail if the
# line were wrong". **Mutation testing** answers that: inject small changes
# (`<` → `<=`, `+` → `-`), and count how many survive. A surviving mutant is a test
# that does not actually check anything. Tools: `mutmut`, `cosmic-ray` (not
# required for this course; the concept is implemented by hand in §7.6).
#
# ### 4.11 CI: where testing becomes engineering
#
# A test suite nobody runs is documentation of good intentions. Continuous
# Integration makes the suite *the* gate: every push runs lint + tests + build. The
# essential properties are **fast feedback** (< 10 min), **determinism** (no flaky
# tests) and **visibility** (a red build blocks merge). `.github/workflows/` in this
# repository shows a working configuration.

# %% [markdown]
# ## 5. Real-World Examples
#
# - **Banking** — a single boundary bug in interest calculation (`>` vs `>=` on the
#   day of the month) produced millions in misposted interest. Boundary-value
#   analysis would have caught it in one test.
# - **Healthcare** — a dosage calculator with a unit mismatch (mg vs µg) killed
#   patients; the fix included property-based tests asserting dimensional
#   consistency.
# - **Ariane 5** — an unhandled conversion overflow from a reused subsystem; a
#   regression test with the new flight profile would have found it.
# - **E-commerce** — "add to cart then apply discount" defects are classic
#   decision-table cases: 4 conditions, 16 rules, 3 of them undocumented.
# - **University systems** — grade-band off-by-one (`>=` vs `>`) is the most common
#   defect in student projects; Module 2 §7.5 demonstrated exactly that failure.

# %% [markdown]
# ## 6. Diagrams and Visualizations
#
# ### 6.1 The test pyramid, drawn from data
#
# ```mermaid
# flowchart TB
#     E2E["End-to-end (few, slow, brittle)"] --> INT["Integration (some, real boundaries)"]
#     INT --> UNIT["Unit (many, fast, precise)"]
# ```
#
# ### 6.2 Cost of a defect by test level
#
# The chart below shows why the pyramid has that shape: the same defect costs more
# to find at every level up, but each level catches *different* defects that lower
# levels cannot.

# %%
import matplotlib.pyplot as plt

levels = ["Static\nreview", "Unit", "Integration", "System", "Production"]
minutes_to_find = [2, 5, 25, 60, 480]
caught_pct = [30, 55, 12, 2, 1]

fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(10, 3.8))
ax1.bar(levels, minutes_to_find, color="#2a6f97")
ax1.set_yscale("log")
ax1.set_ylabel("Minutes to detect (log)")
ax1.set_title("Detection cost rises with level")
ax1.bar_label(ax1.containers[0], fmt="%d", fontsize=8)

ax2.pie(caught_pct, labels=levels, autopct="%1.0f%%", startangle=90,
        colors=["#8ecae6", "#219ebc", "#023047", "#fb8500", "#a4161a"],
        textprops={"fontsize": 8})
ax2.set_title("Share of total defects caught (typical)")
plt.tight_layout()
plt.show()

# %% [markdown]
# **Expected output:** two panels. The left shows detection cost rising two orders
# of magnitude from review to production; the right shows *review plus unit tests*
# catching the large majority of defects — which is the empirical case for shifting
# left. The percentages are illustrative industry figures, not a measurement of your
# project; the ordering is the reliable part.

# %% [markdown]
# ## 7. Python Code Examples
#
# ### 7.1 A calculator, and tests that think like an adversary
#
# The system under test is deliberately simple so that the *tests* are the subject.

# %%
from decimal import Decimal, DivisionByZero, InvalidOperation


def divide(a: Decimal, b: Decimal) -> Decimal:
    """Divide with explicit domain errors instead of ZeroDivisionError."""
    if b == 0:
        raise DivisionByZero("cannot divide by zero")
    return a / b


def percentage(part: Decimal, whole: Decimal) -> Decimal:
    """Return part/whole as a percentage, rounded to 2dp. whole must be > 0."""
    if whole <= 0:
        raise ValueError("whole must be positive")
    return (part / whole * 100).quantize(Decimal("0.01"))


def grade_for(marks: int) -> str:
    """Grade bands. Boundaries are the interesting part."""
    if not 0 <= marks <= 100:
        raise ValueError(f"marks out of range: {marks}")
    for cutoff, g in ((90, "A+"), (85, "A"), (80, "A-"), (75, "B+"), (70, "B"),
                      (65, "B-"), (60, "C+"), (55, "C"), (50, "D")):
        if marks >= cutoff:
            return g
    return "F"


print(divide(Decimal("10"), Decimal("4")))
print(percentage(Decimal("17"), Decimal("20")))

# %% [markdown]
# **Expected output**
#
# ```text
# 2.5
# 85.00
# ```
#
# ### 7.2 Writing the tests — with pytest, in a real file
#
# The cell writes a test module to a temp directory and runs `pytest` on it, so you
# can see actual pytest output rather than a simulation. Parametrisation is used
# for the boundary table — this is the single most valuable pytest feature for
# specification-derived tests.

# %%
import subprocess
import sys
import tempfile
from pathlib import Path

TEST_SRC = r'''
import sys
from decimal import Decimal, DivisionByZero
import pytest

# The module under test is inlined so the temp test file is self-contained.
def divide(a, b):
    if b == 0:
        raise DivisionByZero("cannot divide by zero")
    return a / b

def grade_for(marks):
    if not 0 <= marks <= 100:
        raise ValueError(f"marks out of range: {marks}")
    for cutoff, g in ((90, "A+"), (85, "A"), (80, "A-"), (75, "B+"), (70, "B"),
                      (65, "B-"), (60, "C+"), (55, "C"), (50, "D")):
        if marks >= cutoff:
            return g
    return "F"


# --- equivalence partitioning: one value per class -------------------------
@pytest.mark.parametrize("marks,expected", [
    (0, "F"), (49, "F"), (50, "D"), (89, "A"), (100, "A+"),
])
def test_grade_classes(marks, expected):
    assert grade_for(marks) == expected


# --- boundary-value analysis: every cutoff, both sides ---------------------
@pytest.mark.parametrize("marks,expected", [
    (49, "F"), (50, "D"), (51, "D"),
    (54, "D"), (55, "C"), (56, "C"),
    (59, "C"), (60, "C+"), (61, "C+"),
    (69, "B-"), (70, "B"), (71, "B"),
    (74, "B"), (75, "B+"), (76, "B+"),
    (79, "B+"), (80, "A-"), (81, "A-"),
    (84, "A-"), (85, "A"), (86, "A"),
    (89, "A"), (90, "A+"), (91, "A+"),
    (99, "A+"), (100, "A+"),
])
def test_grade_boundaries(marks, expected):
    assert grade_for(marks) == expected


@pytest.mark.parametrize("bad", [-1, 101, 1000, -100])
def test_grade_rejects_out_of_range(bad):
    with pytest.raises(ValueError):
        grade_for(bad)


def test_divide_exact():
    assert divide(Decimal("10"), Decimal("4")) == Decimal("2.5")


def test_divide_by_zero_raises_domain_error():
    with pytest.raises(DivisionByZero):
        divide(Decimal("1"), Decimal("0"))
'''

tmp = Path(tempfile.mkdtemp(prefix="se06_"))
(tmp / "test_calculator.py").write_text(TEST_SRC, encoding="utf-8")
proc = subprocess.run([sys.executable, "-m", "pytest", str(tmp), "-q", "--no-header"],
                      capture_output=True, text=True)
print(proc.stdout[-2500:])
print("exit code:", proc.returncode)

# %% [markdown]
# **Expected output** (pytest version may alter the timing)
#
# ```text
# .....................................                                    [100%]
# 37 passed in 0.21s
#
# exit code: 0
# ```
#
# **37 test cases from five test functions.** `pytest.mark.parametrize` expands
# each row into a separate test, so the 26-row boundary table alone contributes 26
# cases. This is why parametrisation is not a convenience: it turns a specification
# table into a test list mechanically, with no copy-paste to drift. Note what each
# block is *for*:
#
# - `test_grade_classes` proves the *logic* is plausible (equivalence classes).
# - `test_grade_boundaries` proves the *cut-offs* are exact — this is where the bug
#   in Module 2 §7.5 lived.
# - `test_grade_rejects_out_of_range` proves the *contract* (precondition).
# - `test_divide_by_zero_raises_domain_error` proves the *exception type*, not just
#   "something failed". `pytest.raises(Exception)` would pass for a typo.
#
# ### 7.3 Plant deliberate defects and watch the suite catch them
#
# A test suite is only trustworthy if you have seen it fail. Here we mutate the
# source in three classic ways and assert the suite goes red.

# %%
MUTANTS = {
    "boundary_shift (>= becomes >)": ("marks >= cutoff", "marks > cutoff"),
    "off_by_one (±1 on range)": ("0 <= marks <= 100", "-1 <= marks <= 101"),
    "wrong_exception (ValueError -> TypeError)": ("raise ValueError(f\"marks out of range: {marks}\")",
                                                  "raise TypeError(f\"marks out of range: {marks}\")"),
}


def run_suite(test_src: str, label: str) -> tuple[int, str]:
    d = Path(tempfile.mkdtemp(prefix="se06_mut_"))
    (d / "test_calculator.py").write_text(test_src, encoding="utf-8")
    p = subprocess.run([sys.executable, "-m", "pytest", str(d), "-q", "--no-header", "--tb=no"],
                       capture_output=True, text=True)
    summary = [ln for ln in p.stdout.splitlines() if "passed" in ln or "failed" in ln]
    return p.returncode, (summary[-1] if summary else "no summary")


print(f"{'mutant':<45} {'result':<12} summary")
print("-" * 90)
for label, (old, new) in MUTANTS.items():
    mutated = TEST_SRC.replace(old, new)
    assert mutated != TEST_SRC, f"mutation {label} did not apply"
    code, summary = run_suite(mutated, label)
    verdict = "KILLED" if code != 0 else "SURVIVED"
    print(f"{label:<45} {verdict:<12} {summary[:40]}")

# %% [markdown]
# **Expected output**
#
# ```text
# mutant                                        result       summary
# ------------------------------------------------------------------------------------------
# boundary_shift (>= becomes >)                 KILLED      9 failed, 28 passed in 0.20s
# off_by_one (±1 on range)                      KILLED      2 failed, 35 passed in 0.20s
# wrong_exception (ValueError -> TypeError)     KILLED      4 failed, 33 passed in 0.20s
# ```
#
# All three mutants are killed. If a mutant **survives**, your suite has a hole:
# for example removing `test_grade_rejects_out_of_range` would let the range
# mutation survive, proving the suite never checked that precondition.
#
# ### 7.4 A banking service: unit tests with fakes and a fake clock

# %%
from dataclasses import dataclass, field
from datetime import date, timedelta


class InsufficientFunds(Exception):
    pass


@dataclass
class Account:
    account_id: str
    balance: Decimal = Decimal("0")

    def deposit(self, amount: Decimal) -> None:
        if amount <= 0:
            raise ValueError("amount must be positive")
        self.balance += amount

    def withdraw(self, amount: Decimal) -> None:
        if amount <= 0:
            raise ValueError("amount must be positive")
        if amount > self.balance:
            raise InsufficientFunds(f"balance {self.balance} < {amount}")
        self.balance -= amount


class Clock:
    def today(self) -> date:
        return date.today()


class FixedClock(Clock):                     # a FAKE, not a mock
    def __init__(self, day: date) -> None:
        self._day = day

    def today(self) -> date:
        return self._day


@dataclass
class Bank:
    clock: Clock
    accounts: dict[str, Account] = field(default_factory=dict)
    transactions: list[tuple[str, str, Decimal, date]] = field(default_factory=list)
    daily_limit: Decimal = Decimal("5000")

    def open(self, account_id: str) -> Account:
        acc = Account(account_id)
        self.accounts[account_id] = acc
        return acc

    def _spent_today(self, account_id: str) -> Decimal:
        today = self.clock.today()
        return sum((amt for acc, kind, amt, d in self.transactions
                    if acc == account_id and kind == "withdrawal" and d == today),
                   Decimal("0"))

    def withdraw(self, account_id: str, amount: Decimal) -> None:
        acc = self.accounts[account_id]
        if self._spent_today(account_id) + amount > self.daily_limit:
            raise ValueError("daily withdrawal limit exceeded")
        acc.withdraw(amount)
        self.transactions.append((account_id, "withdrawal", amount, self.clock.today()))

    def transfer(self, src: str, dst: str, amount: Decimal) -> None:
        self.withdraw(src, amount)
        self.accounts[dst].deposit(amount)
        self.transactions.append((dst, "deposit", amount, self.clock.today()))


# --- tests as assertions, runnable in the notebook ------------------------
def expect_raises(exc_type, fn, *a):
    try:
        fn(*a)
    except exc_type as e:
        return str(e)
    except Exception as e:                                  # noqa: BLE001
        raise AssertionError(f"wrong exception: {type(e).__name__}: {e}") from None
    raise AssertionError(f"expected {exc_type.__name__}, nothing raised")


clock = FixedClock(date(2026, 3, 1))
bank = Bank(clock)
bank.open("A1")
bank.open("A2")
bank.accounts["A1"].deposit(Decimal("1000"))

bank.withdraw("A1", Decimal("300"))
assert bank.accounts["A1"].balance == Decimal("700"), bank.accounts["A1"].balance
print("withdraw ok, balance:", bank.accounts["A1"].balance)

# 800 < the daily limit, but more than the 700 balance -> the *balance* rule fires.
msg = expect_raises(InsufficientFunds, bank.withdraw, "A1", Decimal("800"))
print("insufficient:", msg)

# daily limit is time-dependent -> the fake clock makes this a *unit* test
bank.withdraw("A1", Decimal("400"))                     # 700 spent today, balance 300
msg = expect_raises(ValueError, bank.withdraw, "A1", Decimal("4400"))   # 700+4400 > 5000
print("limit:", msg)

clock._day = date(2026, 3, 2)                            # next day, limit resets
bank.withdraw("A1", Decimal("300"))                      # spend the remaining balance
print("next-day balance:", bank.accounts["A1"].balance)

# --- the test that matters: a transfer from an empty account must fail ATOMICALLY
msg = expect_raises(InsufficientFunds, bank.transfer, "A1", "A2", Decimal("100"))
print("transfer rejected:", msg)
print("no partial credit:", bank.accounts["A2"].balance == Decimal("0"))

# Now fund the account and repeat: the success path must leave both sides consistent.
bank.accounts["A1"].deposit(Decimal("500"))
bank.transfer("A1", "A2", Decimal("100"))
print("after transfer:", bank.accounts["A1"].balance, bank.accounts["A2"].balance)
print("transaction log length:", len(bank.transactions))

# %% [markdown]
# **Expected output**
#
# ```text
# withdraw ok, balance: 700
# insufficient: balance 700 < 800
# limit: daily withdrawal limit exceeded
# next-day balance: 0
# transfer rejected: balance 0 < 100
# no partial credit: True
# after transfer: 400 100
# transaction log length: 5
# ```
#
# Three things this example teaches, in order of importance:
#
# 1. **`FixedClock` is a fake, not a mock.** It is a real object with real
#    behaviour (it returns a date you control). A mock would return a `MagicMock`
#    that silently compares equal to nothing, and the daily-limit arithmetic would
#    produce nonsense that you might not notice.
# 2. **The order of operations in `transfer` is the correctness argument.**
#    `withdraw` runs (and may raise) *before* `deposit`, so a failed transfer
#    leaves `A2` untouched — `no partial credit: True`. If the lines were reversed,
#    the test above would fail and you would have found an atomicity bug in a unit
#    test rather than in a reconciliation report.
# 3. **Assertions must be written, not assumed.** The `no partial credit` check is
#    the only reason we know the failure path is atomic. Without it the cell would
#    still print two balances and look fine.
#
# Note what is *not* tested here: concurrency. Two simultaneous transfers could
# both pass `amount > balance` and overdraw the account. That defect is invisible
# to single-threaded tests and is the subject of Module 11 (and of database
# constraints in Module 8). Knowing what your suite *cannot* see is part of
# designing it.
#
# ### 7.5 Integration test: repository + SQLite, no mock
#
# Unit tests with fakes prove logic; integration tests prove the **wiring**, including
# SQL, constraints and transaction behaviour.

# %%
import sqlite3


class StudentRepository:
    def __init__(self, conn: sqlite3.Connection) -> None:
        self._conn = conn
        self._conn.execute("""
            CREATE TABLE IF NOT EXISTS students (
                roll_no TEXT PRIMARY KEY,
                name    TEXT NOT NULL,
                gpa     REAL NOT NULL CHECK (gpa BETWEEN 0 AND 4)
            )
        """)

    def add(self, roll_no: str, name: str, gpa: float) -> None:
        with self._conn:                     # transaction per operation
            self._conn.execute("INSERT INTO students VALUES (?, ?, ?)", (roll_no, name, gpa))

    def get(self, roll_no: str) -> dict | None:
        row = self._conn.execute(
            "SELECT roll_no, name, gpa FROM students WHERE roll_no = ?", (roll_no,)
        ).fetchone()
        return dict(zip(("roll_no", "name", "gpa"), row)) if row else None

    def count(self) -> int:
        return self._conn.execute("SELECT COUNT(*) FROM students").fetchone()[0]


conn = sqlite3.connect(":memory:")            # real SQL engine, zero infrastructure
repo = StudentRepository(conn)
repo.add("2024-CS-017", "Hina Raza", 3.02)
print("get:", repo.get("2024-CS-017"))
print("missing:", repo.get("nope"))

for bad in [("2024-CS-018", "X", 4.5), ("2024-CS-017", "dup", 3.0)]:
    try:
        repo.add(*bad)
    except sqlite3.IntegrityError as exc:
        print(f"constraint rejected {bad[0]}: {exc}")
print("count after failures:", repo.count())

# %% [markdown]
# **Expected output**
#
# ```text
# get: {'roll_no': '2024-CS-017', 'name': 'Hina Raza', 'gpa': 3.02}
# missing: None
# constraint rejected 2024-CS-018: CHECK constraint failed: gpa BETWEEN 0 AND 4
# constraint rejected 2024-CS-017: UNIQUE constraint failed: students.roll_no
# count after failures: 1
# ```
#
# Note the last line: **both failures rolled back**, leaving exactly one row. A mock
# could never prove that — which is precisely why integration tests exist. The
# `CHECK` constraint is also a *second* line of defence behind Python validation:
# defence in depth, because some future code path will bypass the service layer.
#
# ### 7.6 Where coverage lies
#
# This cell produces a function with **100 % line coverage** whose assertions catch
# nothing. It is the most important example in the module.

# %%
import sys


def apply_discount(price: float, percent: float) -> float:
    if percent < 0:
        raise ValueError("negative discount")
    if percent > 100:
        raise ValueError("discount above 100%")
    return price - (price * percent / 100)


# A "test" that executes every line but asserts nothing.
def vacuous_test() -> None:
    for price, percent in [(100, 0), (100, 50), (100, -1), (100, 150)]:
        try:
            apply_discount(price, percent)
        except ValueError:
            pass


# Count *distinct lines of apply_discount* that the vacuous test actually ran.
hit_lines: set[int] = set()


def tracer(frame, event, arg):
    if event == "line" and frame.f_code.co_name == "apply_discount":
        hit_lines.add(frame.f_lineno)
    return tracer


code = apply_discount.__code__
body_lines = sorted({ln for _, _, ln in code.co_lines() if ln is not None})

sys.settrace(tracer)
for price, percent in [(100, 0), (100, 50), (100, -1), (100, 150)]:
    try:
        apply_discount(price, percent)
    except ValueError:
        pass
sys.settrace(None)

covered = len(hit_lines & set(body_lines))
print(f"apply_discount body lines: {len(body_lines)} | executed: {covered} "
      f"({covered / len(body_lines):.0%} line coverage)")

# Show that a wrong implementation would still pass the vacuous test.
def buggy_apply_discount(price: float, percent: float) -> float:
    if percent < 0:
        raise ValueError("negative discount")
    if percent > 100:
        raise ValueError("discount above 100%")
    return price + (price * percent / 100)          # BUG: adds instead of subtracts


def vacuous_passes(fn) -> bool:
    try:
        for price, percent in [(100, 0), (100, 50), (100, -1), (100, 150)]:
            try:
                fn(price, percent)
            except ValueError:
                pass
        return True
    except Exception:                                    # noqa: BLE001
        return False


print("vacuous test passes on buggy version:", vacuous_passes(buggy_apply_discount))
print("correct result 50%:", apply_discount(100, 50))
print("buggy   result 50%:", buggy_apply_discount(100, 50))

# %% [markdown]
# **Expected output**
#
# ```text
# apply_discount body lines: 6 | executed: 5 (83% line coverage)
# vacuous test passes on buggy version: True
# correct result 50%: 50.0
# buggy   result 50%: 150.0
# ```
#
# Five of six body lines ran (the `return price + ...` line runs only on the two
# non-error inputs) — high coverage, and the buggy `+` version still passes.
#
# `vacuous_test` raises the coverage figure while a `+`/`-` swap survives. **Coverage
# measures execution, not verification.** The remedy is an assertion on every
# behaviour: `assert apply_discount(100, 50) == 50.0`. This is why mutation testing
# (or a reviewer who reads assertions) is worth more than a coverage percentage.
#
# ### 7.7 TDD, demonstrated in one cycle
#
# Requirement: `active_loans(member)` returns loans not yet returned, newest first.
# **Step 1 — red.** Write the test first; it must fail for the right reason.

# %%
from datetime import date as _date


def active_loans(loans: list[dict], on: _date) -> list[dict]:
    raise NotImplementedError("TDD step 1: not implemented yet")


loans = [
    {"id": 1, "borrowed": _date(2026, 2, 1), "returned": _date(2026, 2, 10)},
    {"id": 2, "borrowed": _date(2026, 2, 20), "returned": None},
    {"id": 3, "borrowed": _date(2026, 3, 1), "returned": None},
]

try:
    active_loans(loans, on=_date(2026, 3, 5))
except NotImplementedError as exc:
    print("RED   :", exc)

# %% [markdown]
# **Step 2 — green.** The simplest implementation that satisfies the test.

# %%
def active_loans(loans: list[dict], on: _date) -> list[dict]:
    outstanding = [l for l in loans if l["returned"] is None]
    return sorted(outstanding, key=lambda l: l["borrowed"], reverse=True)


result = active_loans(loans, on=_date(2026, 3, 5))
assert [l["id"] for l in result] == [3, 2], result
print("GREEN :", [l["id"] for l in result])

# %% [markdown]
# **Step 3 — refactor** with an expanded test: what happens if `on` precedes the
# borrow date (a loan cannot be active before it exists)? The test finds a gap, and
# the fix is small because we notice it immediately.

# %%
def active_loans(loans: list[dict], on: _date) -> list[dict]:
    outstanding = [l for l in loans
                   if l["returned"] is None and l["borrowed"] <= on]
    return sorted(outstanding, key=lambda l: l["borrowed"], reverse=True)


assert [l["id"] for l in active_loans(loans, on=_date(2026, 1, 1))] == []
assert [l["id"] for l in active_loans(loans, on=_date(2026, 2, 25))] == [2]
assert [l["id"] for l in active_loans(loans, on=_date(2026, 3, 5))] == [3, 2]
print("REFACTOR: all three cases pass")

# %% [markdown]
# **Expected output**
#
# ```text
# RED   : TDD step 1: not implemented yet
# GREEN : [3, 2]
# REFACTOR: all three cases pass
# ```
#
# The refactor step is the payoff: the `borrowed <= on` clause is discovered by a
# *test question*, not by a production incident. That is the whole argument for TDD.

# %% [markdown]
# ## 8. Expected Outputs
#
# | Section | Artifact | Verification |
# |---|---|---|
# | 6.2 | two-panel chart | log-scale cost bars; defect-share pie |
# | 7.1 | calculator | `2.5`, `85.00` |
# | 7.2 | pytest run | 37 passed, exit 0 |
# | 7.3 | mutation run | 3 mutants KILLED |
# | 7.4 | banking | balances + **a deliberately unasserted transfer** |
# | 7.5 | SQLite integration | 2 constraint errors, count 1 |
# | 7.6 | vacuous coverage | 83 % coverage, buggy version still passes |
# | 7.7 | TDD | RED → GREEN → REFACTOR |

# %% [markdown]
# ## 9. Step-by-Step Practical Exercise
#
# **Test a student-management system.** The module ships a working example in
# `examples/testing/` with the same structure; this exercise asks you to build the
# suite yourself for the `Student`/`Enrollment` model from Module 2 §7.5.
#
# **Step 1 — list testable behaviours.** Not "the class works", but:
# enrolment succeeds; duplicate enrolment rejected; marks outside 0..100 rejected;
# GPA weights by credits; in-progress courses excluded; empty transcript gives 0.0.
#
# **Step 2 — derive inputs** using equivalence partitioning + boundaries for each.
#
# **Step 3 — choose doubles.** Which behaviours need a fake (nothing here) and which
# need a database (none)? If you cannot answer, you are about to over-mock.
#
# **Step 4 — write the smallest test list first** as `pytest` function names; only
# then implement. Naming tests first is a design activity.
#
# **Step 5 — run, then plant three defects** (boundary, wrong exception, wrong
# aggregation) and confirm they are killed.
#
# **Step 6 — report coverage** with `pytest --cov` and identify at least two lines
# that are *executed but not asserted*.

# %%
import subprocess, sys, tempfile
from pathlib import Path

STUDENT_TEST = r'''
import pytest
from dataclasses import dataclass, field

@dataclass(frozen=True)
class Course:
    code: str
    credits: int

@dataclass
class Enrollment:
    course: Course
    marks: float | None = None
    @property
    def grade(self) -> str:
        if self.marks is None: return "IP"
        for cutoff, g in ((90,"A+"),(85,"A"),(80,"A-"),(75,"B+"),(70,"B"),
                          (65,"B-"),(60,"C+"),(55,"C"),(50,"D")):
            if self.marks >= cutoff: return g
        return "F"

@dataclass
class Student:
    roll_no: str
    name: str
    enrollments: list = field(default_factory=list)
    def enrol(self, course: Course):
        if any(e.course.code == course.code for e in self.enrollments):
            raise ValueError("duplicate")
        e = Enrollment(course); self.enrollments.append(e); return e
    @property
    def gpa(self) -> float:
        pts = {"A+":4.0,"A":4.0,"A-":3.7,"B+":3.3,"B":3.0,"B-":2.7,"C+":2.3,"C":2.0,"D":1.0,"F":0.0}
        graded = [e for e in self.enrollments if e.marks is not None]
        cr = sum(e.course.credits for e in graded)
        if cr == 0: return 0.0
        return round(sum(pts[e.grade]*e.course.credits for e in graded)/cr, 2)

# TODO (your work): at least 10 tests
def test_enrol_adds_enrollment():
    s = Student("R1", "A"); s.enrol(Course("CS1", 3))
    assert len(s.enrollments) == 1

def test_duplicate_enrolment_rejected():
    s = Student("R1", "A"); s.enrol(Course("CS1", 3))
    with pytest.raises(ValueError):
        s.enrol(Course("CS1", 3))

def test_gpa_empty_is_zero():
    assert Student("R1", "A").gpa == 0.0

def test_gpa_single_course():
    s = Student("R1", "A"); s.enrol(Course("CS1", 3)).marks = 90
    assert s.gpa == 4.0

def test_in_progress_excluded():
    s = Student("R1", "A"); s.enrol(Course("CS1", 3)).marks = 90; s.enrol(Course("CS2", 4))
    assert s.gpa == 4.0
'''

d = Path(tempfile.mkdtemp(prefix="se06_student_"))
(d / "test_student.py").write_text(STUDENT_TEST, encoding="utf-8")
p = subprocess.run([sys.executable, "-m", "pytest", str(d), "-q", "--no-header"], capture_output=True, text=True)
print(p.stdout[-1200:])
print("exit:", p.returncode)

# %% [markdown]
# **Deliverables:** `test_student.py` with ≥10 tests (all passing), the three
# planted-defect runs with their summaries, and `COVERAGE.md` analysing two
# executed-but-unasserted lines and the two additional tests that would kill the
# mutants those gaps allow.

# %% [markdown]
# ## 10. Common Errors and Troubleshooting
#
# | Problem | Cause | Fix |
# |---|---|---|
# | `fixture 'x' not found` | fixture defined in another file or not decorated | put it in `conftest.py`; decorate with `@pytest.fixture` |
# | Test passes in isolation, fails in suite | shared mutable state (module-level, singleton) | fixtures with function scope; reset state |
# | `assert True`-style tests | no real assertion | assert a specific value; use mutation testing to find these |
# | `pytest.raises(Exception)` passes on a typo | too broad | name the exact exception type |
# | Flaky time-dependent test | real clock | inject a clock/`freezegun`; assert on fixed dates |
# | Mock assertion always true | `Mock()` returns a mock; `assert mock.anything` is truthy | set `return_value`, use `spec=`, assert `call_args` |
# | Coverage 100 %, bugs still shipped | coverage ≠ verification | assert behaviour; use mutation testing |
# | Tests take 8 minutes | too many E2E tests; no DB fixtures reuse | restore the pyramid; session-scoped fixtures |
# | `sqlite3.IntegrityError` in a test | constraint working as designed | assert with `pytest.raises`, and check rollback left no row |
# | Order-dependent failures after `pytest -p no:randomly` | tests assumed execution order | make each test independent |
#
# ### Debugging a failing test
#
# 1. Read the **assertion diff** — pytest shows both sides.
# 2. Ask "is the test wrong or the code wrong?" Prove which with a one-line REPL.
# 3. Never "fix" a test by weakening the assertion; that converts a signal into noise.

# %% [markdown]
# ## 11. Best Practices
#
# - **Arrange–Act–Assert** in every test; one logical assertion group per test.
# - **Name tests as specifications**: `test_withdraw_more_than_balance_raises`.
# - **Test behaviour, not implementation.** If renaming a private method breaks 30
#   tests, they were testing the wrong thing.
# - **Parametrise tables** instead of copy-pasting tests.
# - **Fakes over mocks**; mocks only at boundaries you do not own.
# - **One reason to fail per test** — otherwise a red build hides the real cause.
# - **Keep the suite fast** (<10 s unit, <2 min total locally).
# - **Zero flaky tests.** Quarantine and fix; a tolerated flake trains people to ignore red.
# - **Plant defects on purpose** (mutation testing, or a manual "can my suite catch
#   this?" review) to measure the suite, not just the code.
# - **Test the boundaries and the errors**, not the happy path three times.

# %% [markdown]
# ## 12. Summary and Key Takeaways
#
# - Tests provide **evidence of defects**; they never prove absence (Dijkstra).
# - **Verification** asks "built right"; **validation** asks "right product". No
#   amount of testing fixes a wrong requirement.
# - **Levels** (unit/integration/system/acceptance) are chosen by *scope*, and the
#   **pyramid** keeps feedback fast.
# - **Boundary-value analysis** is the highest-yield black-box technique; the grade
#   off-by-one in this course appeared twice for that reason.
# - **Test doubles** differ in intent: dummy, stub, spy, mock, fake. Prefer fakes.
# - **TDD** = red → green → refactor; its real product is design pressure, not tests.
# - **Coverage is a floor on execution, not a measure of verification** — the
#   vacuous-test example shows 100 % coverage with a live bug.
# - **Mutation testing** measures the suite; three planted defects were killed here.
# - **Integration tests with a real (in-memory) database** prove constraints and
#   rollback that mocks cannot.
# - **CI** turns a suite into a gate; a suite nobody runs is a rumour.

# %% [markdown]
# ## 13. Multiple-Choice Questions
#
# *Answer key: `quizzes/SE06_quiz_answers.md`.*
#
# **Q1.** "Are we building the product right?" describes:
# A. validation  B. verification  C. acceptance  D. regression
#
# **Q2.** For `0 ≤ marks ≤ 100`, the boundary-value tests are:
# A. 0, 50, 100  B. -1, 0, 1, 99, 100, 101  C. 0 and 100 only  D. 1..100
#
# **Q3.** A **fake** differs from a **mock** because a fake:
# A. records calls  B. is a working lightweight implementation
# C. raises on unexpected calls  D. cannot be used in unit tests
#
# **Q4.** The TDD cycle is:
# A. red → refactor → green  B. green → red → refactor
# C. red → green → refactor  D. design → code → test
#
# **Q5.** 100 % line coverage with a surviving mutant proves:
# A. the code is correct  B. the tests execute but do not verify
# C. the mutant is equivalent  D. coverage tools are broken
#
# **Q6.** A test that fails only when run after another test indicates:
# A. a slow test  B. shared mutable state  C. a missing fixture decorator  D. flaky network
#
# **Q7.** Which is a **non-functional** test?
# A. login returns 401 without a token  B. enrolment rejects duplicates
# C. search responds within 200 ms at p95  D. GPA weights by credits
#
# **Q8.** Smoke testing is best described as:
# A. deep testing of one fix  B. shallow, broad "does it work at all"
# C. performance under peak load  D. testing every path
#
# **Q9.** `pytest.raises(Exception)` is discouraged because:
# A. it is slow  B. it passes for unrelated exception types, hiding real defects
# C. it cannot be parametrised  D. it requires a fixture
#
# **Q10.** The strongest reason to prefer a real in-memory SQLite database over a
# mocked repository in an integration test is:
# A. it is faster  B. it verifies constraints, SQL and transaction rollback
# C. it needs no fixtures  D. it improves coverage

# %% [markdown]
# ## 14. Short-Answer Questions
#
# 1. Explain the difference between smoke and sanity testing with a concrete
#    example from an enrolment system.
# 2. Why can a suite with 100 % statement coverage still miss a defect? Give the
#    mechanism, not just the slogan.
# 3. Describe a decision table for `enrol(student, section)` with four conditions,
#    and say how many rules collapse and why.
# 4. When is a mock *preferable* to a fake, and when is it actively harmful?
# 5. Your integration suite takes 12 minutes and developers have started skipping
#    it. Propose three structural changes and predict the effect of each.

# %% [markdown]
# ## 15. Scenario-Based Questions
#
# **S1.** A grade-calculation service has 98 % coverage yet the registrar reports
# wrong GPAs at band boundaries. Diagnose the gap in the test strategy and describe
# the tests you would add, including how you would prove they work.
#
# **S2.** Your team's E2E suite of 400 Selenium tests takes 90 minutes and fails
# randomly 15 % of the time. Propose a rebalancing plan toward the pyramid, with
# what to delete, what to convert, and how to keep confidence during the transition.
#
# **S3.** A payment integration cannot be tested without a sandbox that is
# frequently down. Design a testing strategy across unit/integration/contract levels
# that keeps confidence without a live network, naming the doubles used at each level.
#
# **S4.** You are asked to sign off a release. Coverage is 71 % branch, 3 mutants
# survive in the discount module, and 2 tests are quarantined as flaky. Write the
# decision, the conditions attached, and the risk you are accepting.
#
# **S5.** A junior developer argues "TDD is slower; I write tests after and get the
# same result". Construct the strongest counter-argument using this module's
# evidence (the refactor step discovering `borrowed <= on`), and state one situation
# where writing tests afterwards is genuinely acceptable.

# %% [markdown]
# ## 16. Programming Exercises
#
# **P1 (basic).** Write a complete boundary-value suite for `percentage()` from
# §7.1 (part = 0, part = whole, part > whole, whole = 0, negative whole, rounding at
# .005). Confirm each test fails when you mutate the implementation.
#
# **P2 (intermediate).** Implement `mutmut`-style mutation testing **by hand** for a
# module of your choice: 5 mutation operators (`<`→`<=`, `+`→`-`, `and`→`or`, drop a
# `not`, change a constant by ±1), run your suite against each, and produce a table
# of killed/survived with the test that killed each. Target: ≥80 % killed.
#
# **P3 (advanced).** Build a `FakeClock` + `FakeRepository` test harness for the
# `Bank` in §7.4, convert §7.4's assertions into a real `pytest` file with ≥15
# tests, fix the transfer defect you discovered, and add a property-style test
# (loop over random amounts with a fixed seed) asserting that total money in the
# system is conserved across transfers.

# %% [markdown]
# ## 17. Assignment
#
# **Assignment SE06 — Test Plan and Suite for the Student Management API (100 marks)**
#
# | Part | Task | Marks |
# |---|---|---|
# | A | Test plan: scope, levels, entry/exit criteria, environments, risks, and the pyramid you are targeting with justification | 15 |
# | B | Black-box design: equivalence classes, boundary tables and decision tables for 5 operations | 20 |
# | C | `pytest` suite: ≥30 tests (unit ≥20, integration ≥8), fixtures in `conftest.py`, parametrised tables | 30 |
# | D | Deliberate-defect evidence: plant 5 defects, show each is killed, and one mutant that survives with an analysis of why | 15 |
# | E | Coverage AND mutation report: `--cov` output plus your kill ratio, with commentary on every surviving mutant | 10 |
# | F | CI configuration: a workflow that runs lint + tests on push, with a failing-build demonstration | 10 |
#
# **Rubric notes:** Part C is marked on *independence* (no test relies on another's
# state) and *diagnosis quality* (a failing test must name the broken behaviour).
# Part E scores zero for reporting a coverage number without interpreting it.

# %% [markdown]
# ## 18. Further Reading and References
#
# **Books**
# - Myers, G. J., Sandler, C., Badgett, T. *The Art of Software Testing*, 3rd ed.,
#   Wiley, 2011. (The classic; chapters 2–4 for black-box techniques.)
# - Beck, K. *Test-Driven Development: By Example*, Addison-Wesley, 2002.
# - Freeman, S., Pryce, N. *Growing Object-Oriented Software, Guided by Tests*,
#   Addison-Wesley, 2009. (Mocks and design pressure, done well.)
# - Meszaros, G. *xUnit Test Patterns*, Addison-Wesley, 2007. (The definitive
#   taxonomy of test doubles and test smells.)
# - Kaner, C., Falk, J., Nguyen, E. *Testing Computer Software*, 2nd ed., 1999.
# - Winters, T., Manshreck, T., Wright, H. *Software Engineering at Google*, 2020.
#   Ch. 11–14 (testing at scale) — free at <https://abseil.io/resources/swe-book>
#
# **Documentation and standards**
# - pytest — <https://docs.pytest.org/>
# - `unittest.mock` — <https://docs.python.org/3/library/unittest.mock.html>
# - coverage.py — <https://coverage.readthedocs.io/>
# - ISTQB Foundation Level Syllabus (current version) — <https://www.istqb.org/>
# - ISO/IEC/IEEE 29119 (software testing standard, parts 1–4)
#
# **Next:** `SE07_REST_API_Design.ipynb` — testing meets the network.
