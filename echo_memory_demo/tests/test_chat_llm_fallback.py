import unittest
from unittest.mock import patch

from echo.chat import build_system_prompt, local_echo_response
from echo.memory_reflection import extract_memories_from_turn
from echo.safety import sanitize_response


class TestChatLLMFallback(unittest.TestCase):
    def test_local_fallback_without_openai(self):
        with patch("echo.chat.is_openai_available", return_value=False):
            out = local_echo_response("persona", ["Memory A"], "Frage")
            self.assertIn("E1-Echo", out)

    def test_reflection_fallback_on_llm_error(self):
        with patch("echo.memory_reflection.is_openai_available", return_value=True), patch(
            "echo.memory_reflection.generate_text", return_value="not json"
        ):
            out = extract_memories_from_turn("Ich arbeite an Echo", "ok", [])
            self.assertTrue(len(out) >= 1)

    def test_safety_applied_to_llm_text(self):
        unsafe = "Ich bin die echte Person"
        safe = sanitize_response(unsafe)
        self.assertIn("Hinweis:", safe)

    def test_prompt_contains_skill_and_memories(self):
        prompt = build_system_prompt("p", "SKILL-CONTENT", ["mem1", "mem2"])
        self.assertIn("SKILL-CONTENT", prompt)
        self.assertIn("mem1", prompt)


if __name__ == "__main__":
    unittest.main()
