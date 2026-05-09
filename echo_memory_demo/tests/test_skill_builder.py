import unittest
from pathlib import Path

from echo.skill_builder import build_default_safety_rules, build_skill_md


class TestSkillBuilder(unittest.TestCase):
    def test_skill_contains_sections(self):
        content = build_skill_md(
            {"values": "Wert A", "rejections": "Ablehnung B", "never_claim": "Mein Echo darf nie für mich Entscheidungen treffen."},
            {"avg_sentence_length": 10, "common_terms": ["echo"], "recurring_themes": ["identität"], "metaphor_candidates": []},
            build_default_safety_rules(),
            "semantic:2",
        )
        self.assertIn("## 1. Identity", content)
        self.assertIn("## 6. Memory Policy", content)
        self.assertIn("## 8. Safety Rules", content)
        self.assertIn("nie für mich Entscheidungen", content)

    def test_chat_skill_file_loadable(self):
        path = Path("echo_memory_demo/data/generated_skill.md")
        if path.exists():
            self.assertTrue(path.read_text(encoding="utf-8").startswith("# Echo Skill"))


if __name__ == "__main__":
    unittest.main()
