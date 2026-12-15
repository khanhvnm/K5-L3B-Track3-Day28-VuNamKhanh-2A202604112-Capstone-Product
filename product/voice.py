"""Giọng nói → lõi: chuẩn hoá mã đơn từ transcript (Ngày 26)."""
from __future__ import annotations

import re

WORD2DIGIT = {"không": "0", "linh": "0", "một": "1", "mốt": "1", "hai": "2", "ba": "3", "bốn": "4",
              "tư": "4", "năm": "5", "lăm": "5", "sáu": "6", "bảy": "7", "bẩy": "7", "tám": "8", "chín": "9"}
FILLERS = {"à", "ừ", "ờ", "thì", "là", "số"}            # "không" KHÔNG phải từ đệm: trong mã đơn nó là số 0
AFTER_NEGATION = {"nhớ", "biết", "rõ", "chắc", "nghe", "phải"}   # "không nhớ", "không phải"...: phủ định
_WRITTEN = re.compile(r"\b(dh)[\s\-]?(\d{3})\b", re.I)
_REJECTED = re.compile(r"chứ không phải(?: là)?(?: đơn| mã)*\s+$")   # "DH-321 chứ không phải DH-123"


def _spoken_codes(low: str) -> list[tuple[int, int, str | None]]:
    """Mọi mã đọc bằng lời: (đầu, cuối, mã). Mã đọc dở (1–2 chữ số) có mã = None."""
    found: list[tuple[int, int, str | None]] = []
    for head in re.finditer("đê hát", low):
        tokens = list(re.finditer(r"[^\s,.!?]+", low[head.end():]))
        digits: list[str] = []
        end = head.end()
        for i, m in enumerate(tokens):
            tok = m.group(0)
            following = tokens[i + 1].group(0) if i + 1 < len(tokens) else ""
            if tok == "không" and following in AFTER_NEGATION:
                break
            if tok in WORD2DIGIT:
                digits.append(WORD2DIGIT[tok])
                end = head.end() + m.end()
            elif tok not in FILLERS:
                break
            if len(digits) == 3:
                break
        if digits:
            found.append((head.start(), end, "DH-" + "".join(digits) if len(digits) == 3 else None))
    return found


def parse(transcript: str) -> dict:
    """Trả slot theo hợp đồng giong_noi (docs/CONTRACTS.md)."""
    out = {"order_id": None, "confidence": 0.0, "evidence": "", "ask_back": True}
    low = transcript.lower()
    codes = [(m.start(), m.end(), f"DH-{m.group(2)}", 0.95) for m in _WRITTEN.finditer(transcript)]
    codes += [(start, end, oid, 0.8) for start, end, oid in _spoken_codes(low)]
    codes = [c for c in codes if not _REJECTED.search(low[:c[0]])]
    if codes:
        # Khách tự sửa thì mã nói SAU CÙNG là mã thật. Nếu mã đó đọc dở thì hỏi lại, không quay về mã cũ.
        start, end, oid, confidence = max(codes)
        if oid is not None:
            out.update(order_id=oid, confidence=confidence, evidence=transcript[start:end], ask_back=False)
    return out
