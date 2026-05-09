from __future__ import annotations

import math
import re
from datetime import datetime, timezone

from .memory_schema import MemoryItem, MemoryType

TOKEN_RE = re.compile(r"[\wäöüÄÖÜß-]+")


def _tokens(text: str) -> set[str]:
    return {t.lower() for t in TOKEN_RE.findall(text)}


def _recency_weight(iso_ts: str) -> float:
    try:
        dt = datetime.fromisoformat(iso_ts.replace("Z", "+00:00")).astimezone(timezone.utc)
    except ValueError:
        return 0.5
    days = max((datetime.now(timezone.utc) - dt).days, 0)
    return math.exp(-days / 180)


def retrieve(query: str, memories: list[MemoryItem], top_k: int = 5,
             type_filter: MemoryType | None = None, topic_filter: str | None = None) -> list[tuple[MemoryItem, float]]:
    q = _tokens(query)
    scored: list[tuple[MemoryItem, float]] = []
    for m in memories:
        if type_filter and m.type != type_filter:
            continue
        if topic_filter and (m.topic or "").lower() != topic_filter.lower():
            continue
        overlap = len(q & _tokens(m.content + " " + " ".join(m.tags))) / max(1, len(q))
        score = overlap * 0.65 + m.importance * 0.25 + _recency_weight(m.updated_at) * 0.10
        if score > 0:
            scored.append((m, score))
    scored.sort(key=lambda x: x[1], reverse=True)
    return scored[:top_k]
