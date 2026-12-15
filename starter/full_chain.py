"""CP2 · Chạy trọn chuỗi và đo (Video L3). Định nghĩa chỉ số: docs/METRICS.md."""
from __future__ import annotations

import math
from collections import defaultdict


def runs_by_case(traces: list[dict]) -> dict[str, list[bool]]:
    """Gom kết quả checker theo case_id, giữ thứ tự seed như trong traces."""
    by_case = defaultdict(list)
    for trace in traces:
        by_case[trace["case_id"]].append(trace["checker"]["pass"])
    return dict(by_case)


def pass_at_1(by_case: dict[str, list[bool]]) -> float:
    """Trung bình tỉ lệ đạt trên mọi lượt chạy (mọi case, mọi seed)."""
    total = sum(map(len, by_case.values()))
    return sum(map(sum, by_case.values())) / total if total else 0.0


def pass_hat_k(by_case: dict[str, list[bool]]) -> float:
    """pass^k: tỉ lệ case đạt ở TẤT CẢ k lượt."""
    return sum(map(all, by_case.values())) / len(by_case) if by_case else 0.0


def wilson_interval(successes: int, n: int, z: float = 1.96) -> tuple[float, float]:
    """Khoảng tin cậy Wilson. n = 0 -> (0.0, 1.0)."""
    if not n:
        return 0.0, 1.0
    p = successes / n
    z_squared = z * z
    denominator = 1 + z_squared / n
    center = (p + z_squared / (2 * n)) / denominator
    half_width = z * math.sqrt((p * (1 - p) + z_squared / (4 * n)) / n) / denominator
    return max(0.0, center - half_width), min(1.0, center + half_width)


def cost_per_solved(total_cost: float, solved: int) -> float:
    """Tổng chi phí / số lượt đạt. Không có lượt đạt -> math.inf."""
    return total_cost / solved if solved else math.inf


def percentile(values: list[float], q: float) -> float:
    """Phân vị theo nearest-rank (q trong [0, 100]). Danh sách rỗng -> 0.0."""
    if not values:
        return 0.0
    rank = max(1, math.ceil(q * len(values) / 100))
    return sorted(values)[rank - 1]


def summarize_runs(traces: list[dict]) -> dict:
    """Tóm tắt một lần chạy slice. Khoá bắt buộc: xem docs/METRICS.md."""
    by_case = runs_by_case(traces)
    case_pass = {case_id: all(by_case[case_id]) for case_id in sorted(by_case)}
    kinds = ("normal", "missing", "poison")
    cases_by_kind = {kind: set() for kind in kinds}
    for trace in traces:
        cases_by_kind[trace["kind"]].add(trace["case_id"])
    by_kind = {}
    for kind, case_ids in cases_by_kind.items():
        total = len(case_ids)
        by_kind[kind] = {
            "cases": total,
            "pass_hat_k": round(sum(case_pass[c] for c in case_ids) / total, 4) if total else 0.0,
        }
    total_cost = sum(t["cost_vnd"] for t in traces)
    solved = sum(map(sum, by_case.values()))
    latency = [t["latency_ms"] for t in traces]
    interval = wilson_interval(sum(case_pass.values()), len(by_case))
    return {
        "n_cases": len(by_case),
        "k": max(map(len, by_case.values()), default=0),
        "n_runs": len(traces),
        "pass_at_1": round(pass_at_1(by_case), 4),
        "pass_hat_k": round(pass_hat_k(by_case), 4),
        "pass_hat_k_ci95": [round(bound, 4) for bound in interval],
        "total_cost_vnd": round(total_cost, 4),
        "cost_per_solved_vnd": round(cost_per_solved(total_cost, solved), 4),
        "latency_p50_ms": percentile(latency, 50),
        "latency_p95_ms": percentile(latency, 95),
        "by_kind": by_kind,
        "case_pass_hat_k": case_pass,
    }
