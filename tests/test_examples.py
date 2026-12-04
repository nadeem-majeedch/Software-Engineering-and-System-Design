"""Tests for the runnable course examples.

Run with:  pytest -q tests/test_examples.py

These are the same behaviours the notebooks teach, asserted so that a change to an
example cannot silently break the documentation.
"""

from __future__ import annotations

from datetime import date, timedelta
from decimal import Decimal

import pytest

from examples.design_patterns import pipeline
from examples.microservices.run_demo import (
    CircuitBreaker,
    InventoryService,
    OrderService,
    OutOfStock,
    PaymentService,
    ProductService,
)
from examples.oop.library_system import (
    Book,
    BorrowLimitExceeded,
    Copy,
    CopyUnavailable,
    Library,
    LibraryError,
    Member,
)
from examples.solid.notifications import (
    Dispatcher,
    EmailChannel,
    Notification,
    RecordingChannel,
    RetryingChannel,
    SmsChannel,
)
from examples.system_design import capacity
from examples.testing.fines import days_until_cap, fine


# --- OOP: library ----------------------------------------------------------------


def make_library(copies: int = 4, capacity: int = 3):
    book = Book("978-0-00-000000-0", "Design Patterns", Decimal("45.00"))
    library = Library()
    for i in range(copies):
        library.add_copy(Copy(f"c{i}", book))
    member = Member("s1", "Hina Raza")
    library.register(member)
    return library, member, book


def test_loan_limit_is_enforced_at_the_boundary():
    library, member, _ = make_library()
    for cid in ("c0", "c1", "c2"):
        member.borrow(library.copy(cid), date(2026, 9, 1))
    assert len(member.active_loans()) == 3
    with pytest.raises(BorrowLimitExceeded):
        member.borrow(library.copy("c3"), date(2026, 9, 1))


def test_fine_is_zero_on_due_date_and_one_day_later():
    library, member, _ = make_library()
    loan = member.borrow(library.copy("c0"), date(2026, 9, 1))
    assert loan.due_on == date(2026, 9, 15)
    assert loan.fine(date(2026, 9, 15)) == Decimal("0.00")
    assert loan.fine(date(2026, 9, 16)) == Decimal("0.50")


def test_fine_is_capped_at_replacement_value():
    library, member, book = make_library()
    loan = member.borrow(library.copy("c0"), date(2026, 9, 1))
    assert loan.fine(date(2030, 1, 1)) == book.replacement_value


def test_lost_copy_cannot_be_borrowed():
    library, member, _ = make_library()
    library.copy("c0").mark_lost()
    with pytest.raises(CopyUnavailable):
        member.borrow(library.copy("c0"), date(2026, 9, 1))


def test_unknown_member_is_a_domain_error():
    library, _, _ = make_library()
    with pytest.raises(LibraryError):
        library.member("nobody")


def test_returned_loan_is_no_longer_active():
    library, member, _ = make_library()
    loan = member.borrow(library.copy("c0"), date(2026, 9, 1))
    loan.close(date(2026, 9, 10))
    assert member.active_loans() == []


# --- SOLID: notifications -------------------------------------------------------


def test_routes_choose_the_expected_channels():
    email, sms = EmailChannel(), SmsChannel(lambda to, body: None)
    dispatcher = Dispatcher({"email": email, "sms": sms})
    assert dispatcher.dispatch(Notification("s1", "grade_published", "x")) == ["email"]
    assert dispatcher.dispatch(Notification("s2", "seat_opened", "y")) == ["email", "sms"]
    assert len(email.sent) == 2 and len(sms.sent) == 1


def test_missing_channel_is_reported_not_raised():
    dispatcher = Dispatcher({"email": EmailChannel()})
    assert dispatcher.dispatch(Notification("s1", "seat_opened", "z")) == ["email"]
    assert any("missing channel: sms" in line for line in dispatcher.log)


def test_retrying_decorator_is_bounded():
    class AlwaysFails(RecordingChannel):
        def send(self, notification):
            raise ConnectionError("down")

    retrying = RetryingChannel(AlwaysFails(), attempts=2)
    with pytest.raises(RuntimeError, match="failed after 2 attempts"):
        retrying.send(Notification("s1", "grade_published", "x"))


# --- Patterns: pipeline ---------------------------------------------------------


def test_strict_pipeline_stops_on_first_failure():
    built = pipeline.build(["require_name", "normalise_email"])
    record, errors = built.run({"name": "", "email": "A@B.COM"})
    assert errors == ["require_name: missing name"]
    assert record["email"] == "A@B.COM"       # the later step never ran


def test_lenient_pipeline_collects_all_errors():
    built = pipeline.build(["require_name", "clamp_bio"], strict=False)
    _, errors = built.run({"name": "Omar", "email": "o@example.edu", "bio": "x" * 250})
    assert errors and "clamp_bio" in errors[0]


def test_unknown_step_names_the_known_ones():
    with pytest.raises(KeyError, match="known"):
        pipeline.build(["does_not_exist"])


# --- Testing: fines -------------------------------------------------------------


@pytest.mark.parametrize(
    "returned, expected",
    [(date(2026, 1, 1), 0), (date(2026, 1, 2), 50), (date(2026, 1, 3), 100),
     (date(2026, 2, 1), 1_550)],
)
def test_fine_values(returned, expected):
    assert fine(date(2026, 1, 1), returned) == expected


def test_fine_is_capped():
    assert fine(date(2026, 1, 1), date(2027, 1, 1)) == 5_000


def test_days_until_cap_matches_the_cap_behaviour():
    base = date(2026, 1, 1)
    day = days_until_cap()
    assert fine(base, base + timedelta(days=day)) == 5_000
    assert fine(base, base + timedelta(days=day - 1)) < 5_000


# --- Microservices: saga --------------------------------------------------------


def make_order_service():
    return OrderService(ProductService(), InventoryService(), PaymentService())


def test_confirmed_order_reduces_stock_once():
    service = make_order_service()
    order = service.place("SKU-1", 1, key="k1")
    assert order["state"] == "confirmed"
    assert service.inventory.stock["SKU-1"] == 1


def test_replayed_order_is_the_same_order():
    service = make_order_service()
    first = service.place("SKU-1", 1, key="k1")
    again = service.place("SKU-1", 1, key="k1")
    assert again["id"] == first["id"]
    assert service.inventory.stock["SKU-1"] == 1


def test_payment_failure_releases_the_reservation():
    service = make_order_service()
    service.payments.fail_next = True
    order = service.place("SKU-1", 1, key="k2")
    assert order["state"] == "cancelled"
    assert "payment failed" in order["reason"]
    assert service.inventory.stock["SKU-1"] == 2


def test_out_of_stock_cancels_without_charging():
    service = make_order_service()
    service.inventory.stock["SKU-1"] = 0
    order = service.place("SKU-1", 1, key="k3")
    assert order["state"] == "cancelled"
    assert "out of stock" in order["reason"]
    assert service.payments.charges == {}


def test_breaker_opens_after_threshold_failures():
    breaker = CircuitBreaker(threshold=2)
    for _ in range(2):
        with pytest.raises(Exception):
            breaker.call(lambda: (_ for _ in ()).throw(OutOfStock("x")))
    assert breaker.open is True
    with pytest.raises(Exception, match="circuit open"):
        breaker.call(lambda: None)


# --- System design: capacity ----------------------------------------------------


def test_littles_law():
    assert capacity.concurrency(600, 45) == pytest.approx(27.0)


def test_quorum_overlap_rule():
    rows = capacity.quorum_overlaps(5)
    by_pair = {(r["W"], r["R"]): r for r in rows}
    assert by_pair[(2, 2)]["guaranteed_overlap"] is False
    assert by_pair[(3, 3)]["guaranteed_overlap"] is True
    assert by_pair[(1, 1)]["worst_case_overlap"] == 0


def test_instances_include_headroom():
    assert capacity.instances_needed(5_000, 900) == 8
    assert capacity.instances_needed(900, 900) == 2


def test_cache_effect_is_a_weighted_sum():
    result = capacity.cache_effect(0.9, 1.0, 40.0, 1_000, 4_600)
    assert result["effective_ms"] == pytest.approx(4.9)
    assert result["backend_rps"] == pytest.approx(460.0)
