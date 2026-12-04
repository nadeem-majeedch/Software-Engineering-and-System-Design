"""A validation/transform pipeline: registry (creational) + chain (behavioural).

Run with:  python -m examples.design_patterns.pipeline

Adding a step requires a new function plus one registry entry -- no edit to `Pipeline`
or to existing steps. That is the variation point the pattern is paid for.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Callable

Step = Callable[[dict], dict]


class StepFailed(Exception):
    """Raised by a step when the record cannot be processed."""


@dataclass
class Pipeline:
    steps: list[tuple[str, Step]] = field(default_factory=list)
    strict: bool = True

    def add(self, name: str, step: Step) -> "Pipeline":
        self.steps.append((name, step))
        return self

    def run(self, record: dict) -> tuple[dict, list[str]]:
        """Return (record, errors). In strict mode the first failure stops the pipeline."""
        errors: list[str] = []
        current = dict(record)
        for name, step in self.steps:
            try:
                current = step(current)
            except StepFailed as exc:
                errors.append(f"{name}: {exc}")
                if self.strict:
                    break
        return current, errors


# --- steps: each is a plain function, which is all a Strategy needs in Python --------


def require_fields(*names: str) -> Step:
    def step(record: dict) -> dict:
        missing = [n for n in names if not str(record.get(n, "")).strip()]
        if missing:
            raise StepFailed(f"missing {', '.join(missing)}")
        return record

    return step


def normalise_email(record: dict) -> dict:
    if "email" in record:
        record["email"] = str(record["email"]).strip().lower()
    return record


def clamp_length(field_name: str, limit: int) -> Step:
    def step(record: dict) -> dict:
        value = record.get(field_name)
        if isinstance(value, str) and len(value) > limit:
            raise StepFailed(f"{field_name} exceeds {limit} characters")
        return record

    return step


REGISTRY: dict[str, Step] = {
    "require_name": require_fields("name", "email"),
    "normalise_email": normalise_email,
    "clamp_bio": clamp_length("bio", 200),
}


def build(names: list[str], strict: bool = True) -> Pipeline:
    pipeline = Pipeline(strict=strict)
    for name in names:
        try:
            pipeline.add(name, REGISTRY[name])
        except KeyError as exc:
            raise KeyError(f"unknown step {name!r}; known: {sorted(REGISTRY)}") from exc
    return pipeline


def _demo() -> None:
    pipeline = build(["require_name", "normalise_email", "clamp_bio"])
    ok, errors = pipeline.run({"name": "Hina", "email": "  Hina@Example.EDU "})
    print("clean record:", ok, "| errors:", errors)

    bad, errors = pipeline.run({"name": "", "email": "x@example.edu"})
    print("strict failure:", errors)

    lenient = build(["require_name", "normalise_email", "clamp_bio"], strict=False)
    _, errors = lenient.run({"name": "Omar", "email": "o@example.edu", "bio": "x" * 250})
    print("lenient errors:", errors)
    print("known steps:", sorted(REGISTRY))


if __name__ == "__main__":
    _demo()
