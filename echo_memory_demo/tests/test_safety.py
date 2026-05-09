import unittest

from echo.memory_reflection import extract_candidate_memories
from echo.safety import sanitize_response


class TestSafety(unittest.TestCase):
    def test_identity_claim_sanitized(self):
        out = sanitize_response("Ich bin die echte Person")
        self.assertIn("Hinweis:", out)

    def test_reflection_no_chatlogs(self):
        items = extract_candidate_memories("Ich arbeite an Echo", "Assistant: ok")
        for item in items:
            self.assertNotIn("user:", item.content.lower())
            self.assertNotIn("assistant:", item.content.lower())


if __name__ == "__main__":
    unittest.main()
