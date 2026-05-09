import unittest

from echo.life_novel_parser import (
    estimate_completeness,
    extract_candidate_memory_items,
    extract_style_markers,
    split_sections,
)


class TestLifeNovelParser(unittest.TestCase):
    def test_sections_detected(self):
        text = "## 1. Wer ich bin\nIch bin X\n## 13. Werte und Überzeugungen\nMir ist wichtig Y"
        sections = split_sections(text)
        self.assertIn("1. Wer ich bin", sections)
        self.assertIn("13. Werte und Überzeugungen", sections)

    def test_completeness_score(self):
        sections = {"A": "kurz", "B": "x" * 100, "C": "y" * 120}
        result = estimate_completeness(sections)
        self.assertIn("score", result)

    def test_style_and_candidates(self):
        text = "Ich bin ruhig. Mir ist wichtig Klarheit. Ich hoffe auf Resonanz."
        style = extract_style_markers(text)
        cand = extract_candidate_memory_items(text)
        self.assertTrue(len(style["common_terms"]) >= 0)
        self.assertTrue(len(cand) >= 2)
        self.assertTrue(all(len(c["content"]) <= 240 for c in cand))


if __name__ == "__main__":
    unittest.main()
