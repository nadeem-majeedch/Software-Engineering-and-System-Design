"""Library lending domain: encapsulation, composition and injected dates.

Run with:  python -m examples.oop.library_system

The module is deliberately small but complete: it enforces its rules in the objects
themselves, uses Decimal for money, and never reads the clock inside a calculation.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import date, timedelta
from decimal import Decimal

LOAN_DAYS = 14
DAILY_FINE = Decimal("0.50")
MAX_LOANS = 3


class LibraryError(Exception):
    """Base class for errors a caller can act on."""


class BorrowLimitExceeded(LibraryError):
    pass


class CopyUnavailable(LibraryError):
    pass


class NotFound(LibraryError):
    pass


@dataclass(frozen=True)
class Book:
    isbn: str
    title: str
    replacement_value: Decimal


@dataclass
class Copy:
    copy_id: str
    book: Book
    lost: bool = False

    def mark_lost(self) -> None:
        self.lost = True

    def available(self) -> bool:
        return not self.lost


@dataclass
class Loan:
    copy: Copy
    member_id: str
    borrowed_on: date
    due_on: date
    returned_on: date | None = None

    def is_overdue(self, as_of: date) -> bool:
        return self.returned_on is None and as_of > self.due_on

    def fine(self, as_of: date) -> Decimal:
        """Fine in currency units: DAILY_FINE per whole day late, capped.

        Late days are counted from the day after the due date, so a return on the due
        date is free and a return the next day costs one day.
        """
        end = self.returned_on or as_of
        days_late = (end - self.due_on).days
        if days_late <= 0:
            return Decimal("0.00")
        return min(DAILY_FINE * days_late, self.copy.book.replacement_value)

    def close(self, on: date) -> Decimal:
        self.returned_on = on
        return self.fine(on)


@dataclass
class Member:
    member_id: str
    name: str
    loans: list[Loan] = field(default_factory=list)

    def active_loans(self) -> list[Loan]:
        return [loan for loan in self.loans if loan.returned_on is None]

    def borrow(self, copy: Copy, on: date) -> Loan:
        if not copy.available():
            raise CopyUnavailable(f"copy {copy.copy_id} is lost")
        if len(self.active_loans()) >= MAX_LOANS:
            raise BorrowLimitExceeded(f"{self.member_id} already has {MAX_LOANS} loans")
        loan = Loan(copy=copy, member_id=self.member_id, borrowed_on=on,
                    due_on=on + timedelta(days=LOAN_DAYS))
        self.loans.append(loan)
        return loan


class Library:
    """A thin collection object: it finds things, it does not hold the rules."""

    def __init__(self) -> None:
        self._copies: dict[str, Copy] = {}
        self._members: dict[str, Member] = {}

    def add_copy(self, copy: Copy) -> None:
        self._copies[copy.copy_id] = copy

    def register(self, member: Member) -> None:
        self._members[member.member_id] = member

    def copy(self, copy_id: str) -> Copy:
        try:
            return self._copies[copy_id]
        except KeyError as exc:
            raise NotFound(f"no copy {copy_id}") from exc

    def member(self, member_id: str) -> Member:
        try:
            return self._members[member_id]
        except KeyError as exc:
            raise NotFound(f"no member {member_id}") from exc


def _demo() -> None:
    book = Book("978-0-00-000000-0", "Design Patterns", Decimal("45.00"))
    library = Library()
    for i in range(4):
        library.add_copy(Copy(f"c{i}", book))
    member = Member("s1", "Hina Raza")
    library.register(member)

    first = member.borrow(library.copy("c0"), date(2026, 9, 1))
    for cid in ("c1", "c2"):
        member.borrow(library.copy(cid), date(2026, 9, 1))
    print("active loans:", len(member.active_loans()))
    try:
        member.borrow(library.copy("c3"), date(2026, 9, 1))
    except BorrowLimitExceeded as exc:
        print("fourth loan rejected:", exc)

    print("due date:", first.due_on)
    print("fine on due date:", first.fine(date(2026, 9, 15)))
    print("fine three days late:", first.fine(date(2026, 9, 18)))
    print("fine capped:", first.fine(date(2027, 9, 18)))

    library.copy("c1").mark_lost()
    print("lost copy available:", library.copy("c1").available())
    print("closed loan fine:", first.close(date(2026, 9, 17)))


if __name__ == "__main__":
    _demo()
