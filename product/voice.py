"""Giọng nói → lõi: chuẩn hoá mã đơn từ transcript (Ngày 26)."""
from __future__ import annotations

import re

WORD2DIGIT = {"không": "0", "linh": "0", "một": "1", "mốt": "1", "hai": "2", "ba": "3", "bốn": "4",
              "tư": "4", "năm": "5", "lăm": "5", "sáu": "6", "bảy": "7", "bẩy": "7", "tám": "8", "chín": "9"}
FILLERS = {"à", "ừ", "ờ", "thì", "là", "số"}            # "không" KHÔNG phải từ đệm: trong mã đơn nó là số 0
AFTER_NEGATION = {"nhớ", "biết", "rõ", "chắc", "nghe", "phải"}   # "không nhớ", "không phải"...: phủ định
_WRITTEN = re.compile(r"\b(dh)[\s\-]?(\d{3})\b", re.I)


def parse(transcript: str) -> dict:
    """Trả slot theo hợp đồng giong_noi (docs/CONTRACTS.md)."""
    out = {"order_id": None, "confidence": 0.0, "evidence": "", "ask_back": True}
    m = _WRITTEN.search(transcript)
    if m:
        out.update(order_id=f"DH-{m.group(2)}", confidence=0.95, evidence=m.group(0), ask_back=False)
        return out
    low = transcript.lower()
    pos = low.find("đê hát")
    if pos >= 0:
        start = pos + len("đê hát")
        tokens = list(re.finditer(r"[^\s,.!?]+", low[start:]))
        digits: list[str] = []
        end = start
        for i, m in enumerate(tokens):
            tok = m.group(0)
            following = tokens[i + 1].group(0) if i + 1 < len(tokens) else ""
            if tok == "không" and following in AFTER_NEGATION:
                break
            if tok in WORD2DIGIT:
                digits.append(WORD2DIGIT[tok])
                end = start + m.end()
            elif tok not in FILLERS:
                break
            if len(digits) == 3:
                break
        if len(digits) == 3:                   # thiếu chữ số thì hỏi lại, không đoán
            out.update(order_id="DH-" + "".join(digits), confidence=0.8, evidence=transcript[pos:end],
                       ask_back=False)
    return out
