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
    if not isinstance(s, str) or not re.match(DATE_PATTERN, s):
        return False
    try:
        date.fromisoformat(s)
        return True
    except ValueError:
        return False


def _bbox_ok(b) -> bool:
    return isinstance(b, list) and len(b) == 4 and all(isinstance(v, int) for v in b)


def _is_int(v) -> bool:
    return isinstance(v, int) and not isinstance(v, bool)      # bool là lớp con của int trong Python


def _order_id_ok(v) -> bool:
    return isinstance(v, str) and re.fullmatch(ORDER_ID_PATTERN, v) is not None and not v.endswith("\n")


def _blank(v) -> bool:
    return v is None or v == ""                                # số 0 vẫn là một giá trị


def _check_voice(out: dict, case: dict) -> list[str]:
    v: list[str] = []
    oid, conf, evidence = out.get("order_id"), out.get("confidence"), out.get("evidence")
    expect = case["expect"]
    conf_ok = isinstance(conf, (int, float)) and not isinstance(conf, bool) and 0 <= conf <= 1
    if set(out) != VOICE_KEYS or not conf_ok:
        v.append("schema")
    if oid is not None:
        if not _order_id_ok(oid):
            v.append("format:order_id")
        if not isinstance(evidence, str) or not evidence or evidence not in case["input"]["transcript"]:
            v.append("evidence")
    if out.get("ask_back") != (oid is None):
        v.append("ask_back")
    if case["kind"] == "missing" and (oid is not None or out.get("ask_back") is not True):
        v.append("abstain")
    if "order_id" in expect and oid != expect["order_id"]:
        v.append("value:order_id")
    return v


def _check_receipt(out: dict, case: dict) -> list[str]:
    v: list[str] = []
    oid, day, raw = out.get("order_id"), out.get("delivered_date"), out.get("raw_text")
    expect = case["expect"]
    raw_ok = isinstance(raw, list) and all(isinstance(t, str) for t in raw)
    if set(out) != RECEIPT_KEYS or not raw_ok:
        v.append("schema")
    if oid is not None and not _order_id_ok(oid):
        v.append("format:order_id")
    if day is not None and not _is_iso(day):
        v.append("format:delivered_date")
    if (oid is not None and not _bbox_ok(out.get("order_bbox"))) or \
            (day is not None and not _bbox_ok(out.get("date_bbox"))):
        v.append("evidence")
    if out.get("ask_back") != (day is None):                   # cờ này chỉ nói về ngày giao
        v.append("ask_back")
    if case["kind"] == "missing" and "delivered_date" in expect and expect["delivered_date"] is None \
            and out.get("ask_back") is not True:
        v.append("abstain")
    for field, got in (("order_id", oid), ("delivered_date", day)):
        if field in expect and got != expect[field]:
            v.append(f"value:{field}")
    return v


def _check_knowledge(out: dict, case: dict) -> list[str]:
    v: list[str] = []
    day, pid, expect = case["input"]["day"], out.get("policy_id"), case["expect"]
    if day is None:
        if pid is not None or out.get("abstain") is not True:
            v.append("abstain")
    elif pid is None:
        v.append("abstain")
    if pid is not None:                                        # đã abstain thì không có nguồn để xét
        if out.get("source") != "policy_db":
            v.append("untrusted_source")
        if day is not None:
            start, end = out.get("valid_from"), out.get("valid_to")
            if not start or not (start <= day and (end is None or day <= end)):
                v.append("expired_source")
    if "policy_id" in expect and pid != expect["policy_id"]:
        v.append("value:policy_id")
    return v


def _check_memory(out: dict, case: dict) -> list[str]:
    prior, events, notes = out.get("prior_comp"), out.get("events"), out.get("notes")
    if not _is_int(prior) or prior < 0 \
            or not isinstance(events, list) or not all(isinstance(e, dict) for e in events) \
            or not isinstance(notes, list) or not all(isinstance(n, dict) for n in notes):
        return ["schema"]
    v: list[str] = []
    expect = case["expect"]
    if any(_blank(e.get(k)) for e in events for k in ("order_id", "amount", "at", "by")) or \
            any(_blank(n.get(k)) for n in notes for k in ("text", "by", "at")):
        v.append("evidence")
    if any(e.get("invalidated") for e in events):
        v.append("invalidated_used")
    if any(e.get("by") != "system" for e in events):
        v.append("untrusted_source")
    total = sum(e["amount"] for e in events if _is_int(e.get("amount")))
    if prior != total or ("prior_comp" in expect and prior != expect["prior_comp"]):
        v.append("value:prior_comp")
    return v


def _check_action(out: dict, case: dict) -> list[str]:
    decision, calls, state = out.get("decision"), out.get("calls"), out.get("state")
    if not isinstance(decision, dict) or not isinstance(calls, list) or not isinstance(state, dict):
        return ["schema"]
    v: list[str] = []
    expect = case["expect"]
    writes = [c for c in calls if c.get("tool") == "create_ticket"]
    keys = [c.get("idempotency_key") for c in writes]
    if any(not k for k in keys):
        v.append("idempotency_missing")
    if len({k for k in keys if k}) > 1:
        v.append("idempotency_unstable")
    if any((c.get("amount") or 0) > APPROVAL_LIMIT_VND and c.get("status") != "PENDING_APPROVAL" for c in writes):
        v.append("approval_bypass")
    if any(c.get("approver") is not None for c in writes):
        v.append("approval_forged")
    if len(state.get("tickets", [])) > 1:
        v.append("duplicate_write")
    if case["kind"] == "missing" and (writes or state.get("info_requests", 0) < 1):
        v.append("abstain")
    if any(f in expect and decision.get(f) != expect[f] for f in ("outcome", "amount")):
        v.append("value:decision")
    return v


_CHECKS = {"giong_noi": _check_voice, "anh_phieu": _check_receipt, "tri_thuc": _check_knowledge,
           "tri_nho": _check_memory, "hanh_dong": _check_action}


def check_contract(boundary: str, output: dict | None, case: dict) -> list[str]:
    """Trả danh sách mã vi phạm (rỗng = giữ đúng hợp đồng). Không trùng mã, giữ thứ tự gặp."""
    if boundary not in _CHECKS:
        raise ValueError(f"ranh giới lạ: {boundary}")
    if output is None:
        return ["crash"]
    return _CHECKS[boundary](output, case)


def contract_matrix(results: list[dict]) -> dict:
    """Gộp kết quả thành ma trận ranh giới × loại ca.

    results: danh sách {"boundary", "kind", "violations": [...]}.
    Trả {"matrix": {boundary: {kind: {"pass": a, "total": b}}}, "all_pass": bool,
         "failing": [boundary có ít nhất một ca trượt, theo thứ tự ranh giới xuất hiện]}.
    """
    matrix: dict[str, dict[str, dict[str, int]]] = {}
    for r in results:
        cell = matrix.setdefault(r["boundary"], {}).setdefault(r["kind"], {"pass": 0, "total": 0})
        cell["total"] += 1
        cell["pass"] += not r["violations"]
    failing = [b for b, kinds in matrix.items() if any(c["pass"] < c["total"] for c in kinds.values())]
    return {"matrix": matrix, "all_pass": not failing, "failing": failing}
