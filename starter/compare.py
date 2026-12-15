"""CP4 · So có cặp trước và sau khi sửa, trên CÙNG manifest (Video L3, N20, N23)."""
from __future__ import annotations

from math import comb


def paired_table(before: dict[str, bool], after: dict[str, bool]) -> dict[str, int]:
    """Bảng 2×2 theo case (pass^k). Chỉ xét case có ở cả hai bên.

    Khoá: both_pass, both_fail, fixed (trượt -> đạt), broken (đạt -> trượt).
    """
    paired = {"both_pass": 0, "both_fail": 0, "fixed": 0, "broken": 0}
    labels = {(True, True): "both_pass", (False, False): "both_fail",
              (False, True): "fixed", (True, False): "broken"}
    for case_id in before.keys() & after.keys():
        paired[labels[before[case_id], after[case_id]]] += 1
    return paired


def mcnemar_exact_p(fixed: int, broken: int) -> float:
    """p-value hai phía của kiểm định McNemar chính xác (nhị thức, p = 0,5). Không có cặp lệch -> 1.0."""
    discordant = fixed + broken
    tail = sum(comb(discordant, i) for i in range(min(fixed, broken) + 1))
    return min(1.0, (2 * tail) / (2 ** discordant))


def same_manifest(sha_before: str, sha_after: str, frozen_sha: str) -> bool:
    """Luật "không dời cột gôn": cả hai lần chạy dùng đúng manifest đã đóng băng."""
    return sha_before.strip() == sha_after.strip() == frozen_sha.strip()


def compare_runs(before: dict, after: dict, sha_before: str, sha_after: str, frozen_sha: str) -> dict:
    """before/after: kết quả summarize_runs. Trả bảng so sánh cho results/cp4_compare.json."""
    before_cases, after_cases = before["case_pass_hat_k"], after["case_pass_hat_k"]
    paired = paired_table(before_cases, after_cases)
    before_cost, after_cost = before["cost_per_solved_vnd"], after["cost_per_solved_vnd"]
    return {
        "same_manifest": same_manifest(sha_before, sha_after, frozen_sha),
        "paired": paired,
        "mcnemar_p": round(mcnemar_exact_p(paired["fixed"], paired["broken"]), 6),
        "delta_pass_hat_k": round(after["pass_hat_k"] - before["pass_hat_k"], 4),
        "delta_cost_per_solved_vnd": round(after_cost - before_cost, 4) if after_cost != before_cost else 0.0,
        "regressed_cases": sorted(case_id for case_id in before_cases.keys() & after_cases.keys()
                                  if before_cases[case_id] and not after_cases[case_id]),
    }
