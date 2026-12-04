"""SOLID in one small feature: a notification dispatcher.

Run with:  python -m examples.solid.notifications

Design decisions worth noticing:
  * `Channel` is a port owned by the policy layer (DIP); adapters implement it.
  * A registry keyed by name lets a new channel be added without editing the dispatcher
    (OCP) -- but a new *kind* of rule still means a code change, which is honest.
  * `RetryingChannel` adds behaviour without changing the interface (Decorator).
  * `RecordingChannel` is a test double, not production code.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Callable, Protocol


@dataclass(frozen=True)
class Notification:
    recipient: str
    kind: str
    body: str


class Channel(Protocol):
    name: str

    def send(self, notification: Notification) -> None: ...


class EmailChannel:
    name = "email"

    def __init__(self) -> None:
        self.sent: list[Notification] = []

    def send(self, notification: Notification) -> None:
        self.sent.append(notification)


class SmsChannel:
    name = "sms"

    def __init__(self, gateway: Callable[[str, str], None]) -> None:
        # The awkward third-party signature is adapted here, once.
        self._gateway = gateway
        self.sent: list[Notification] = []

    def send(self, notification: Notification) -> None:
        self._gateway(notification.recipient, notification.body)
        self.sent.append(notification)


class RecordingChannel:
    """Test double: records calls, never fails."""

    name = "recording"

    def __init__(self) -> None:
        self.calls: list[Notification] = []

    def send(self, notification: Notification) -> None:
        self.calls.append(notification)


class RetryingChannel:
    """Decorator: retries a failing channel a bounded number of times."""

    def __init__(self, inner: Channel, attempts: int = 3) -> None:
        self.inner = inner
        self.attempts = attempts
        self.name = inner.name

    def send(self, notification: Notification) -> None:
        last: Exception | None = None
        for _ in range(self.attempts):
            try:
                self.inner.send(notification)
                return
            except Exception as exc:  # noqa: BLE001 - deliberately broad for the demo
                last = exc
        raise RuntimeError(f"{self.name} failed after {self.attempts} attempts") from last


class Dispatcher:
    """Policy: choose channels for a notification kind. No I/O knowledge at all."""

    def __init__(self, channels: dict[str, Channel] | None = None) -> None:
        self._channels: dict[str, Channel] = dict(channels or {})
        self._routes: dict[str, tuple[str, ...]] = {
            "grade_published": ("email",),
            "seat_opened": ("email", "sms"),
        }
        self.log: list[str] = []

    def register(self, channel: Channel) -> None:
        self._channels[channel.name] = channel

    def route(self, kind: str) -> tuple[str, ...]:
        return self._routes.get(kind, ("email",))

    def dispatch(self, notification: Notification) -> list[str]:
        delivered: list[str] = []
        for name in self.route(notification.kind):
            channel = self._channels.get(name)
            if channel is None:
                self.log.append(f"missing channel: {name}")
                continue
            channel.send(notification)
            delivered.append(name)
        self.log.append(f"dispatched {notification.kind} to {delivered}")
        return delivered


def _demo() -> None:
    email = EmailChannel()
    sms = SmsChannel(gateway=lambda to, body: None)
    dispatcher = Dispatcher({"email": email, "sms": sms})

    dispatcher.dispatch(Notification("s1", "grade_published", "Your grade is available"))
    dispatcher.dispatch(Notification("s2", "seat_opened", "A seat opened in CS201-A"))
    print("email sent:", len(email.sent), "| sms sent:", len(sms.sent))
    print("log:", dispatcher.log)

    dispatcher.dispatch(Notification("s1", "unknown_kind", "hello"))
    print("unknown kind routes to:", dispatcher.route("unknown_kind"))

    flaky = RecordingChannel()

    class Flaky(RecordingChannel):
        def __init__(self) -> None:
            super().__init__()
            self.failures = 2

        def send(self, notification: Notification) -> None:
            if self.failures:
                self.failures -= 1
                raise ConnectionError("gateway unavailable")
            super().send(notification)

    retrying = RetryingChannel(Flaky(), attempts=3)
    retrying.send(Notification("s3", "grade_published", "retried"))
    print("retry delivered after 3 attempts:", retrying.inner.calls)  # type: ignore[attr-defined]


if __name__ == "__main__":
    _demo()
