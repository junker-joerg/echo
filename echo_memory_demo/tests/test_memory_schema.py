import unittest

from echo.memory_schema import MemoryItem, MemorySource, MemoryType


class TestMemorySchema(unittest.TestCase):
    def test_valid_item(self):
        item = MemoryItem(
            id="x", type=MemoryType.semantic, content="abc", topic=None,
            entities=[], importance=0.5, confidence=0.5, created_at="2026-01-01T00:00:00+00:00",
            updated_at="2026-01-01T00:00:00+00:00", source=MemorySource.manual, tags=[], metadata={}
        )
        self.assertEqual(item.type, MemoryType.semantic)

    def test_invalid_range(self):
        with self.assertRaises(ValueError):
            MemoryItem(id="x", type=MemoryType.semantic, content="abc", topic=None, entities=[],
                       importance=1.2, confidence=0.1, created_at="x", updated_at="x",
                       source=MemorySource.manual, tags=[], metadata={})


if __name__ == "__main__":
    unittest.main()
