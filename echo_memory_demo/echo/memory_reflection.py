from __future__ import annotations

import json
from uuid import uuid4

from .llm_client import generate_text, is_openai_available
from .memory_schema import MemoryItem, MemorySource, MemoryType, now_iso


def compress_memory(text: str) -> str:
    short = " ".join(text.strip().split())
    return short[:240]


def is_redundant(candidate: MemoryItem, existing_memories: list[MemoryItem]) -> bool:
    c = candidate.content.lower()
    for m in existing_memories:
        if c == m.content.lower() or c in m.content.lower() or m.content.lower() in c:
            return True
    return False


def extract_candidate_memories(user_text: str, assistant_text: str) -> list[MemoryItem]:
    text = user_text.strip()
    if not text:
        return []
    lower = text.lower()
    now = now_iso()
    out: list[MemoryItem] = []

    if "ich arbeite an" in lower:
        out.append(MemoryItem(
            id=f"mem_{uuid4().hex[:10]}", type=MemoryType.episodic,
            content=compress_memory(f"Nutzer berichtet aktuelles Projekt: {text}"), topic="Projekt",
            entities=["Nutzer"], importance=0.78, confidence=0.70,
            created_at=now, updated_at=now, source=MemorySource.reflection, tags=["projekt"], metadata={}
        ))
    key_terms = ["echo", "gss", "archiv", "identität", "ki"]
    if sum(1 for t in key_terms if t in lower) >= 1:
        out.append(MemoryItem(
            id=f"mem_{uuid4().hex[:10]}", type=MemoryType.semantic,
            content=compress_memory("Der Nutzer erwähnt wiederholt Echo/GSS/Archiv/Identität/KI als Kernthemen."),
            topic="Kernthemen", entities=["Nutzer"], importance=0.74, confidence=0.66,
            created_at=now, updated_at=now, source=MemorySource.reflection, tags=["thema"], metadata={}
        ))
    if any(p in lower for p in ["ich mag", "ich will", "mir ist wichtig"]):
        out.append(MemoryItem(
            id=f"mem_{uuid4().hex[:10]}", type=MemoryType.relational,
            content=compress_memory(f"Nutzerpräferenz signalisiert: {text}"), topic="Präferenz",
            entities=["Nutzer"], importance=0.80, confidence=0.72,
            created_at=now, updated_at=now, source=MemorySource.reflection, tags=["präferenz"], metadata={}
        ))
    return [m for m in out if "user:" not in m.content.lower() and "assistant:" not in m.content.lower()]


def _parse_llm_memories(text: str) -> list[MemoryItem]:
    data = json.loads(text)
    out: list[MemoryItem] = []
    now = now_iso()
    for row in data[:5]:
        item = MemoryItem(
            id=f"mem_{uuid4().hex[:10]}",
            type=MemoryType(row.get("type", "semantic")),
            content=compress_memory(str(row.get("content", ""))),
            topic=row.get("topic") or "Chat",
            entities=list(row.get("entities", [])),
            importance=float(row.get("importance", 0.6)),
            confidence=float(row.get("confidence", 0.8)),
            created_at=now,
            updated_at=now,
            source=MemorySource.reflection,
            tags=["llm_reflection"],
            metadata={"origin": "chat_reflection_llm"},
        )
        if item.content:
            out.append(item)
    return out


def extract_memories_from_turn(user_text: str, assistant_text: str, existing_memories: list[MemoryItem]) -> list[MemoryItem]:
    if is_openai_available():
        system = (
            "Extrahiere maximal 5 verdichtete Memory-Objekte als JSON-Liste. "
            "Felder: type(semantic|episodic|relational|emotional), content(max240), topic, entities(list), importance(0..1), confidence(0..1). "
            "Keine rohen Chatlogs, keine erfundenen Fakten, nur aus dem Chatturn." 
        )
        user = f"User: {user_text}\nAssistant: {assistant_text}"
        llm = generate_text(system, user, model="gpt-4.1-mini")
        if llm:
            try:
                cands = _parse_llm_memories(llm)
                return [c for c in cands if not is_redundant(c, existing_memories)]
            except Exception:
                pass
    cands = extract_candidate_memories(user_text, assistant_text)
    return [c for c in cands if not is_redundant(c, existing_memories)]
