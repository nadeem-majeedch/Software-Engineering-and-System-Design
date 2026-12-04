"""A small, deliberately testable function used by Module 06 and the pytest suite.

`fine()` takes the date as a parameter rather than reading the clock, which is what
makes every test below deterministic.
"""

from __future__ import annotations

from datetime import date

DAILY_FINE = 50          # minor units
DEFAULT_CAP = 5_000


def fine(due: date, returned: date, cap: int = DEFAULT_CAP) -> int:
    """Fine in minor units: DAILY_FINE per whole day late, capped at `cap`.

    A return on the due date is free. A return after the cap is reached costs `cap`.
    """
    days_late = (returned - due).days
    if days_late <= 0:
        return 0
    return min(days_late * DAILY_FINE, cap)


def days_until_cap(cap: int = DEFAULT_CAP) -> int:
    """The first late day on which the cap applies (inclusive)."""
    return -(-cap // DAILY_FINE)          # ceiling division
