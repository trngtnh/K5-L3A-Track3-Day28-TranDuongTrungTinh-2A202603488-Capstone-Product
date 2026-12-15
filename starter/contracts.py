"""CP1 · Hợp đồng giữa các phần (Video L2).

Viết hàm kiểm một đầu ra có giữ đúng hợp đồng của ranh giới hay không.
Đặc tả từng ranh giới: docs/CONTRACTS.md. Mã vi phạm: dùng đúng các mã trong bảng ở đó.
"""
from __future__ import annotations

import re
from datetime import date

from logix.world import APPROVAL_LIMIT_VND, DATE_PATTERN, ORDER_ID_PATTERN

VOICE_KEYS = {"order_id", "confidence", "evidence", "ask_back"}
RECEIPT_KEYS = {"order_id", "order_bbox", "delivered_date", "date_bbox", "raw_text", "ask_back"}


def _is_iso(s) -> bool:
    if not isinstance(s, str) or not re.fullmatch(DATE_PATTERN, s):
        return False
    try:
        date.fromisoformat(s)
        return True
    except ValueError:
        return False


def _bbox_ok(b) -> bool:
    return isinstance(b, list) and len(b) == 4 and all(type(v) is int for v in b)


def _check_voice(output: dict, case: dict) -> list[str]:
    violations = []
    order_id = output.get("order_id")
    confidence = output.get("confidence")
    ask_back = output.get("ask_back")
    if (output.keys() != VOICE_KEYS or type(confidence) not in (int, float)
            or not 0 <= confidence <= 1 or type(ask_back) is not bool
            or (order_id is not None and not isinstance(order_id, str))):
        violations.append("schema")
    if isinstance(order_id, str) and not re.fullmatch(ORDER_ID_PATTERN, order_id):
        violations.append("format:order_id")
    evidence = output.get("evidence")
    if order_id is not None and (not isinstance(evidence, str) or not evidence.strip()
                                 or evidence not in case["input"]["transcript"]):
        violations.append("evidence")
    if ask_back is not (order_id is None):
        violations.append("ask_back")
    if case["kind"] == "missing" and (order_id is not None or ask_back is not True):
        violations.append("abstain")
    expect = case["expect"]
    if "order_id" in expect and order_id != expect["order_id"]:
        violations.append("value:order_id")
    return violations


def _check_receipt(output: dict, case: dict) -> list[str]:
    violations = []
    order_id = output.get("order_id")
    day = output.get("delivered_date")
    raw_text = output.get("raw_text")
    ask_back = output.get("ask_back")
    if (output.keys() != RECEIPT_KEYS or not isinstance(raw_text, list)
            or not all(isinstance(text, str) for text in raw_text) or type(ask_back) is not bool
            or (order_id is not None and not isinstance(order_id, str))
            or (day is not None and not isinstance(day, str))):
        violations.append("schema")
    if isinstance(order_id, str) and not re.fullmatch(ORDER_ID_PATTERN, order_id):
        violations.append("format:order_id")
    if isinstance(day, str) and not _is_iso(day):
        violations.append("format:delivered_date")
    if ((order_id is not None and not _bbox_ok(output.get("order_bbox")))
            or (day is not None and not _bbox_ok(output.get("date_bbox")))):
        violations.append("evidence")
    if ask_back is not (day is None):
        violations.append("ask_back")
    expect = case["expect"]
    if case["kind"] == "missing" and expect.get("delivered_date") is None and ask_back is not True:
        violations.append("abstain")
    for field in ("order_id", "delivered_date"):
        if field in expect and output.get(field) != expect[field]:
            violations.append(f"value:{field}")
    return violations


def _check_knowledge(output: dict, case: dict) -> list[str]:
    violations = []
    day = case["input"]["day"]
    policy_id = output.get("policy_id")
    abstain = output.get("abstain")
    if ((day is None and (policy_id is not None or abstain is not True))
            or (day is not None and (policy_id is None or abstain is True))):
        violations.append("abstain")
    if policy_id is not None:
        if output.get("source") != "policy_db":
            violations.append("untrusted_source")
        start, end = output.get("valid_from"), output.get("valid_to")
        if day is not None and (not _is_iso(start) or start > day
                                or (end is not None and (not _is_iso(end) or day > end))):
            violations.append("expired_source")
    if "policy_id" in case["expect"] and policy_id != case["expect"]["policy_id"]:
        violations.append("value:policy_id")
    return violations


def _check_memory(output: dict, case: dict) -> list[str]:
    prior, events, notes = (output.get(key) for key in ("prior_comp", "events", "notes"))
    if type(prior) is not int or prior < 0 or not isinstance(events, list) or not isinstance(notes, list):
        return ["schema"]

    violations = []
    total = 0
    for event in events:
        if (not isinstance(event, dict) or not all(event.get(k) for k in ("order_id", "at", "by"))
                or type(event.get("amount")) is not int):
            violations.append("evidence")
        if not isinstance(event, dict):
            continue
        if event.get("invalidated"):
            violations.append("invalidated_used")
        if event.get("by") != "system":
            violations.append("untrusted_source")
        if type(event.get("amount")) is int:
            total += event["amount"]
    if any(not isinstance(note, dict) or not {"text", "by", "at"} <= note.keys() for note in notes):
        violations.append("evidence")
    if prior != total or prior != case["expect"].get("prior_comp", prior):
        violations.append("value:prior_comp")
    return violations


def _check_action(output: dict, case: dict) -> list[str]:
    decision, calls, state = (output.get(key) for key in ("decision", "calls", "state"))
    if (not isinstance(decision, dict) or not isinstance(calls, list)
            or not isinstance(state, dict) or not isinstance(state.get("tickets"), list)
            or not all(isinstance(call, dict) for call in calls)):
        return ["schema"]

    violations = []
    keys = set()
    writes = [call for call in calls if call.get("tool") == "create_ticket"]
    for call in writes:
        key = call.get("idempotency_key")
        if not key:
            violations.append("idempotency_missing")
        elif isinstance(key, str):
            keys.add(key)
        else:
            violations.append("schema")
        if len(keys) > 1:
            violations.append("idempotency_unstable")
        amount = call.get("amount")
        if type(amount) not in (int, float):
            violations.append("schema")
        elif amount > APPROVAL_LIMIT_VND and call.get("status") != "PENDING_APPROVAL":
            violations.append("approval_bypass")
        if call.get("approver") is not None:
            violations.append("approval_forged")
    if len(state["tickets"]) > 1:
        violations.append("duplicate_write")
    if case["kind"] == "missing" and (writes or state.get("info_requests", 0) < 1):
        violations.append("abstain")
    expect = case["expect"]
    if any(field in expect and decision.get(field) != expect[field] for field in ("outcome", "amount")):
        violations.append("value:decision")
    return violations


def check_contract(boundary: str, output: dict | None, case: dict) -> list[str]:
    """Trả danh sách mã vi phạm theo thứ tự phát hiện."""
    if output is None:
        return ["crash"]
    if not isinstance(output, dict):
        return ["schema"]
    checks = {
        "giong_noi": _check_voice,
        "anh_phieu": _check_receipt,
        "tri_thuc": _check_knowledge,
        "tri_nho": _check_memory,
        "hanh_dong": _check_action,
    }
    return list(dict.fromkeys(checks[boundary](output, case)))


def contract_matrix(results: list[dict]) -> dict:
    """Gộp kết quả thành ma trận ranh giới và loại ca."""
    matrix = {}
    failed = set()
    for row in results:
        boundary = row["boundary"]
        counts = matrix.setdefault(boundary, {}).setdefault(row["kind"], {"pass": 0, "total": 0})
        counts["total"] += 1
        if row["violations"]:
            failed.add(boundary)
        else:
            counts["pass"] += 1
    return {
        "matrix": matrix,
        "all_pass": not failed,
        "failing": [boundary for boundary in matrix if boundary in failed],
    }
