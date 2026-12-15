"""Giọng nói → lõi: chuẩn hoá mã đơn từ transcript (Ngày 26)."""
from __future__ import annotations

import re

WORD2DIGIT = {"không": "0", "linh": "0", "một": "1", "mốt": "1", "hai": "2", "ba": "3", "bốn": "4",
              "tư": "4", "năm": "5", "lăm": "5", "sáu": "6", "bảy": "7", "bẩy": "7", "tám": "8", "chín": "9"}
FILLERS = {"à", "ừ", "ờ", "thì", "là", "số"}   # từ đệm hay gặp: "à", "thì", "không"...
_MENTION = re.compile(r"\bdh(?:\s*-\s*|\s*)(\d{3})\b|\bđê\s+hát\b", re.IGNORECASE)
_TOKEN = re.compile(r"[^\s,.!?;:]+")


def parse(transcript: str) -> dict:
    """Trả slot theo hợp đồng giong_noi (docs/CONTRACTS.md)."""
    out = {"order_id": None, "confidence": 0.0, "evidence": "", "ask_back": True}
    for mention in _MENTION.finditer(transcript):
        digits = mention.group(1)
        end = mention.end()
        confidence = 0.95
        if digits is None:
            spoken = []
            for token in _TOKEN.finditer(transcript, end):
                word = token.group().lower()
                if word in WORD2DIGIT:
                    spoken.append(WORD2DIGIT[word])
                    end = token.end()
                elif word not in FILLERS:
                    break
                if len(spoken) == 3:
                    break
            if len(spoken) != 3:
                continue
            digits = "".join(spoken)
            confidence = 0.8
        out.update(order_id=f"DH-{digits}", confidence=confidence,
                   evidence=transcript[mention.start():end], ask_back=False)
    return out
