"""An in-process e-commerce saga: product, inventory, payment (simulated), order, gateway.

Run with:  python examples/microservices/run_demo.py

No Docker, no broker and no network: each "service" is a class with its own state, and the
gateway calls them the way an HTTP client would. That keeps the *design* visible (data
ownership, saga steps, compensations, idempotency, circuit breaker) without requiring
infrastructure the course cannot assume.

The payment service is simulated. It never contacts a real financial service.
"""

from __future__ import annotations

import uuid
from dataclasses import dataclass, field


class ServiceError(Exception):
    pass


class OutOfStock(ServiceError):
    pass


class PaymentDeclined(ServiceError):
    pass


@dataclass
class ProductService:
    catalogue: dict[str, dict] = field(default_factory=lambda: {
        "SKU-1": {"title": "Notebook", "price": 500},
        "SKU-2": {"title": "Pen", "price": 50},
    })

    def price(self, sku: str) -> int:
        if sku not in self.catalogue:
            raise ServiceError(f"unknown sku {sku}")
        return self.catalogue[sku]["price"]


@dataclass
class InventoryService:
    stock: dict[str, int] = field(default_factory=lambda: {"SKU-1": 2, "SKU-2": 100})
    reservations: dict[str, tuple[str, int]] = field(default_factory=dict)
    seen_keys: dict[str, str] = field(default_factory=dict)

    def reserve(self, sku: str, qty: int, key: str) -> str:
        if key in self.seen_keys:                      # idempotent replay
            return self.seen_keys[key]
        if qty < 1:
            raise ServiceError("quantity must be positive")
        if self.stock.get(sku, 0) < qty:
            raise OutOfStock(f"{sku}: {self.stock.get(sku, 0)} available, {qty} requested")
        self.stock[sku] -= qty
        reservation_id = uuid.uuid4().hex[:8]
        self.reservations[reservation_id] = (sku, qty)
        self.seen_keys[key] = reservation_id
        return reservation_id

    def release(self, reservation_id: str) -> bool:
        entry = self.reservations.pop(reservation_id, None)
        if entry is None:
            return False                                # already released: safe to repeat
        sku, qty = entry
        self.stock[sku] = self.stock.get(sku, 0) + qty
        return True


@dataclass
class PaymentService:
    fail_next: bool = False
    charges: dict[str, int] = field(default_factory=dict)
    seen_keys: dict[str, str] = field(default_factory=dict)

    def charge(self, amount: int, key: str) -> str:
        if key in self.seen_keys:
            return self.seen_keys[key]
        if self.fail_next:
            self.fail_next = False
            raise PaymentDeclined("card declined (simulated)")
        payment_id = uuid.uuid4().hex[:8]
        self.charges[payment_id] = amount
        self.seen_keys[key] = payment_id
        return payment_id

    def refund(self, payment_id: str) -> bool:
        return self.charges.pop(payment_id, None) is not None


@dataclass
class CircuitBreaker:
    threshold: int = 3
    failures: int = 0
    open: bool = False

    def call(self, fn, *args, **kwargs):
        if self.open:
            raise ServiceError("payment service unavailable (circuit open)")
        try:
            result = fn(*args, **kwargs)
        except ServiceError:
            self.failures += 1
            if self.failures >= self.threshold:
                self.open = True
            raise
        self.failures = 0
        return result


@dataclass
class OrderService:
    products: ProductService
    inventory: InventoryService
    payments: PaymentService
    breaker: CircuitBreaker = field(default_factory=CircuitBreaker)
    orders: dict[str, dict] = field(default_factory=dict)
    by_key: dict[str, str] = field(default_factory=dict)

    def place(self, sku: str, qty: int, key: str) -> dict:
        # Idempotency at the *order* level: a retried request returns the first result
        # instead of creating a second order. Without this, the reservation is deduped
        # but the customer still sees two orders, which is the classic retry bug.
        if key in self.by_key:
            return self.orders[self.by_key[key]]

        order_id = uuid.uuid4().hex[:8]
        amount = self.products.price(sku) * qty
        order = {"id": order_id, "sku": sku, "qty": qty, "amount": amount,
                 "state": "pending", "reason": None}
        self.orders[order_id] = order
        self.by_key[key] = order_id

        try:
            reservation = self.inventory.reserve(sku, qty, key=f"reserve:{key}")
        except OutOfStock as exc:
            order.update(state="cancelled", reason=f"out of stock: {exc}")
            return order
        order["state"] = "reserved"
        try:
            payment_id = self.breaker.call(self.payments.charge, amount, key=f"charge:{key}")
        except ServiceError as exc:
            self.inventory.release(reservation)
            order.update(state="cancelled", reason=f"payment failed: {exc}")
            return order

        order.update(state="confirmed", payment_id=payment_id)
        return order


def _demo() -> None:
    order_service = OrderService(ProductService(), InventoryService(), PaymentService())

    print("stock before:", order_service.inventory.stock)
    first = order_service.place("SKU-1", 1, key="order-1")
    print("order 1:", first["state"], "| amount:", first["amount"],
          "| stock:", order_service.inventory.stock)

    replay = order_service.place("SKU-1", 1, key="order-1")
    print("replay returns the same order:", replay["id"] == first["id"],
          "| stock unchanged:", order_service.inventory.stock)

    order_service.payments.fail_next = True
    failed = order_service.place("SKU-1", 1, key="order-2")
    print("order 2:", failed["state"], "|", failed["reason"],
          "| stock restored:", order_service.inventory.stock)

    order_service.place("SKU-1", 1, key="order-3")
    print("after order 3, stock:", order_service.inventory.stock)

    out = order_service.place("SKU-1", 1, key="order-4")
    print("order 4 (no stock):", out["state"], "|", out["reason"])

    for i in range(3):
        order_service.payments.fail_next = True
        order_service.place("SKU-2", 1, key=f"fail-{i}")
    print("breaker open:", order_service.breaker.open)
    blocked = order_service.place("SKU-2", 1, key="order-5")
    print("order 5 while open:", blocked["state"], "|", blocked["reason"])
    print("stock is never negative:", all(v >= 0 for v in order_service.inventory.stock.values()))


if __name__ == "__main__":
    _demo()
