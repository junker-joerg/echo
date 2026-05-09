import unittest

from echo.memory_schema import MemoryItem, MemorySource, MemoryType
from echo.memory_store import MemoryStore


class TestMemoryStore(unittest.TestCase):
    def test_save_load(self):
        store = MemoryStore(":memory:")
        store.init_db()
        item = MemoryItem(id="m1", type=MemoryType.semantic, content="Echo Wissen", topic="Echo", entities=[],
                          importance=0.8, confidence=0.7, created_at="2026-01-01T00:00:00+00:00",
                          updated_at="2026-01-01T00:00:00+00:00", source=MemorySource.manual, tags=[], metadata={})
        store.add_memory(item)
        loaded = store.get_memory("m1")
        self.assertIsNotNone(loaded)
        self.assertEqual(loaded.content, "Echo Wissen")


if __name__ == "__main__":
    unittest.main()
