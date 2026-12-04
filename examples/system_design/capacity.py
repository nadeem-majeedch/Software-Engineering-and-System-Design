"""Capacity, cache and quorum arithmetic as a reusable module (Module 12).

Run with:  python -m examples.system_design.capacity
"""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class Workload:
    name: str
    daily_active_users: int
    actions_per_user_per_day: float
    peak_factor: float = 3.0
    read_write_ratio: float = 9.0
    avg_response_bytes: int = 2_000
    record_bytes: int = 1_000

    def estimate(self) -> dict:
        writes_per_day = self.daily_active_users * self.actions_per_user_per_day
        writes_per_sec = writes_per_day / 86_400
        reads_per_sec = writes_per_sec * self.read_write_ratio
        return {
            "name": self.name,
            "writes/s peak": round(writes_per_sec * self.peak_factor, 1),
            "reads/s peak": round(reads_per_sec * self.peak_factor, 1),
            "egress MB/s peak": round(reads_per_sec * self.peak_factor
                                      * self.avg_response_bytes / 1e6, 1),
            "storage GB/year": round(writes_per_day * 365 * self.record_bytes / 1e9, 1),
        }


def concurrency(throughput_per_s: float, latency_ms: float) -> float:
    """Little's Law: L = λW."""
    return throughput_per_s * latency_ms / 1_000


def cache_effect(hit_ratio: float, cache_ms: float, backend_ms: float,
                 backend_capacity_rps: float, read_rps: float) -> dict:
    effective = hit_ratio * cache_ms + (1 - hit_ratio) * backend_ms
    load = read_rps * (1 - hit_ratio)
    return {
        "hit_ratio": hit_ratio,
        "effective_ms": round(effective, 1),
        "backend_rps": round(load, 1),
        "utilisation": round(load / backend_capacity_rps, 3),
    }


def quorum_overlaps(n: int) -> list[dict]:
    """For every (W, R) pair, does the read set always intersect the write set?"""
    rows = []
    for w in range(1, n + 1):
        for r in range(1, n + 1):
            rows.append({
                "N": n, "W": w, "R": r, "R+W": r + w,
                "guaranteed_overlap": r + w > n,
                "worst_case_overlap": max(0, r + w - n),
            })
    return rows


def instances_needed(peak_rps: float, per_instance_rps: float, headroom: float = 1.3) -> int:
    """Instances required, with headroom, rounded up."""
    if per_instance_rps <= 0:
        raise ValueError("per_instance_rps must be positive")
    return -(-int(peak_rps * headroom) // int(per_instance_rps))


def _demo() -> None:
    for workload in (
        Workload("campus portal", 25_000, 40, read_write_ratio=19),
        Workload("exam portal (release)", 40_000, 3, peak_factor=12, read_write_ratio=49),
    ):
        print(workload.estimate())

    print("concurrency at 600 rps / 45 ms:", concurrency(600, 45))
    print("cache 90%:", cache_effect(0.9, 1, 40, 1_000, 4_600))

    table = quorum_overlaps(5)
    unsafe = [(row["W"], row["R"]) for row in table if not row["guaranteed_overlap"]]
    print("N=5 unsafe (W,R) pairs:", len(unsafe), "| example:", unsafe[:3])
    print("instances for 5 000 rps at 900 rps each:", instances_needed(5_000, 900))


if __name__ == "__main__":
    _demo()
