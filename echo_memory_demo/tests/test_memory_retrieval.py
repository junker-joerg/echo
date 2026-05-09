import unittest

from echo.memory_retrieval import retrieve
from echo.memory_schema import MemoryItem, MemorySource, MemoryType


class TestRetrieval(unittest.TestCase):
    def test_find_echo(self):
        memories = [
            MemoryItem(id="1", type=MemoryType.semantic, content="Digitale Echos sind probabilistisch", topic="Echo",
                       entities=[], importance=0.9, confidence=0.8, created_at="2026-01-01T00:00:00+00:00",
                       updated_at="2026-01-01T00:00:00+00:00", source=MemorySource.seed, tags=["echo"], metadata={}),
            MemoryItem(id="2", type=MemoryType.episodic, content="Meeting", topic="X", entities=[], importance=0.3,
                       confidence=0.5, created_at="2026-01-01T00:00:00+00:00", updated_at="2026-01-01T00:00:00+00:00",
                       source=MemorySource.seed, tags=[], metadata={}),
        ]
        hits = retrieve("Echo", memories, top_k=1)
        self.assertEqual(hits[0][0].id, "1")


if __name__ == "__main__":
    unittest.main()
