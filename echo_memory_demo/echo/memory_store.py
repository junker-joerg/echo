from __future__ import annotations

import json
import sqlite3
from pathlib import Path

from .memory_schema import MemoryItem


class MemoryStore:
    def __init__(self, db_path: str | Path = "echo_memory.db") -> None:
        self.db_path = str(db_path)
        self._conn: sqlite3.Connection | None = None

    def _connect(self) -> sqlite3.Connection:
        if self.db_path == ":memory:":
            if self._conn is None:
                self._conn = sqlite3.connect(":memory:")
                self._conn.row_factory = sqlite3.Row
            return self._conn
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        return conn

    def init_db(self) -> None:
        conn = self._connect()
        with conn:
            conn.execute("""CREATE TABLE IF NOT EXISTS memories (
                id TEXT PRIMARY KEY,
                type TEXT NOT NULL,
                content TEXT NOT NULL,
                topic TEXT,
                entities TEXT NOT NULL,
                importance REAL NOT NULL,
                confidence REAL NOT NULL,
                created_at TEXT NOT NULL,
                updated_at TEXT NOT NULL,
                source TEXT NOT NULL,
                tags TEXT NOT NULL,
                metadata TEXT NOT NULL
            )""")
            conn.execute("CREATE INDEX IF NOT EXISTS idx_mem_type ON memories(type)")
            conn.execute("CREATE INDEX IF NOT EXISTS idx_mem_topic ON memories(topic)")
            conn.execute("CREATE INDEX IF NOT EXISTS idx_mem_importance ON memories(importance)")
            conn.execute("CREATE INDEX IF NOT EXISTS idx_mem_created_at ON memories(created_at)")

    def add_memory(self, item: MemoryItem) -> None:
        conn = self._connect()
        with conn:
            conn.execute("INSERT INTO memories VALUES (?,?,?,?,?,?,?,?,?,?,?,?)", self._row(item))

    def get_memory(self, memory_id: str) -> MemoryItem | None:
        conn = self._connect()
        with conn:
            row = conn.execute("SELECT * FROM memories WHERE id=?", (memory_id,)).fetchone()
        return self._from_row(row) if row else None

    def list_memories(self, limit: int = 100) -> list[MemoryItem]:
        conn = self._connect()
        with conn:
            rows = conn.execute("SELECT * FROM memories ORDER BY created_at DESC LIMIT ?", (limit,)).fetchall()
        return [self._from_row(r) for r in rows]

    def update_memory(self, item: MemoryItem) -> None:
        conn = self._connect()
        with conn:
            conn.execute(
                """UPDATE memories SET type=?, content=?, topic=?, entities=?, importance=?, confidence=?,
                created_at=?, updated_at=?, source=?, tags=?, metadata=? WHERE id=?""",
                self._row(item)[1:] + (item.id,),
            )

    def delete_memory(self, memory_id: str) -> None:
        conn = self._connect()
        with conn:
            conn.execute("DELETE FROM memories WHERE id=?", (memory_id,))

    def load_seed_file(self, seed_file: str | Path) -> int:
        rows = json.loads(Path(seed_file).read_text(encoding="utf-8"))
        inserted = 0
        for entry in rows:
            item = MemoryItem.from_dict(entry)
            if self.get_memory(item.id) is None:
                self.add_memory(item)
                inserted += 1
        return inserted

    def _row(self, item: MemoryItem) -> tuple:
        d = item.to_dict()
        return (
            d["id"], d["type"], d["content"], d["topic"], json.dumps(d["entities"]),
            d["importance"], d["confidence"], d["created_at"], d["updated_at"],
            d["source"], json.dumps(d["tags"]), json.dumps(d["metadata"])
        )

    def _from_row(self, row: sqlite3.Row) -> MemoryItem:
        return MemoryItem.from_dict({
            "id": row["id"], "type": row["type"], "content": row["content"], "topic": row["topic"],
            "entities": json.loads(row["entities"]), "importance": row["importance"], "confidence": row["confidence"],
            "created_at": row["created_at"], "updated_at": row["updated_at"], "source": row["source"],
            "tags": json.loads(row["tags"]), "metadata": json.loads(row["metadata"])
        })
