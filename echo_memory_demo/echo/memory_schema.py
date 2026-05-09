from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime, timezone
from enum import Enum
from typing import Any


class MemoryType(str, Enum):
    semantic = "semantic"
    episodic = "episodic"
    relational = "relational"
    emotional = "emotional"


class MemorySource(str, Enum):
    seed = "seed"
    user_input = "user_input"
    chat = "chat"
    reflection = "reflection"
    manual = "manual"


def now_iso() -> str:
    return datetime.now(timezone.utc).isoformat()


@dataclass
class MemoryItem:
    id: str
    type: MemoryType
    content: str
    topic: str | None
    entities: list[str] = field(default_factory=list)
    importance: float = 0.5
    confidence: float = 0.5
    created_at: str = field(default_factory=now_iso)
    updated_at: str = field(default_factory=now_iso)
    source: MemorySource = MemorySource.manual
    tags: list[str] = field(default_factory=list)
    metadata: dict[str, Any] = field(default_factory=dict)

    def __post_init__(self) -> None:
        self.validate()

    def validate(self) -> None:
        if not self.content or not self.content.strip():
            raise ValueError("content darf nicht leer sein")
        if not isinstance(self.type, MemoryType):
            raise ValueError("type muss MemoryType sein")
        if not isinstance(self.source, MemorySource):
            raise ValueError("source muss MemorySource sein")
        if not 0.0 <= float(self.importance) <= 1.0:
            raise ValueError("importance muss zwischen 0.0 und 1.0 liegen")
        if not 0.0 <= float(self.confidence) <= 1.0:
            raise ValueError("confidence muss zwischen 0.0 und 1.0 liegen")

    def to_dict(self) -> dict[str, Any]:
        return {
            "id": self.id,
            "type": self.type.value,
            "content": self.content,
            "topic": self.topic,
            "entities": self.entities,
            "importance": self.importance,
            "confidence": self.confidence,
            "created_at": self.created_at,
            "updated_at": self.updated_at,
            "source": self.source.value,
            "tags": self.tags,
            "metadata": self.metadata,
        }

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "MemoryItem":
        return cls(
            id=str(data["id"]),
            type=MemoryType(data["type"]),
            content=str(data["content"]),
            topic=data.get("topic"),
            entities=list(data.get("entities", [])),
            importance=float(data.get("importance", 0.5)),
            confidence=float(data.get("confidence", 0.5)),
            created_at=str(data.get("created_at", now_iso())),
            updated_at=str(data.get("updated_at", now_iso())),
            source=MemorySource(data.get("source", "manual")),
            tags=list(data.get("tags", [])),
            metadata=dict(data.get("metadata", {})),
        )
