from __future__ import annotations

import json
import re
from pathlib import Path

from .llm_client import generate_text, is_openai_available


def load_life_novel(path: str) -> str:
    return Path(path).read_text(encoding="utf-8")


def split_sections(text: str) -> dict[str, str]:
    sections: dict[str, list[str]] = {}
    current = "Einleitung"
    sections[current] = []
    for line in text.splitlines():
        if line.startswith("## "):
            current = line[3:].strip()
            sections.setdefault(current, [])
        else:
            sections[current].append(line)
    return {k: "\n".join(v).strip() for k, v in sections.items()}


def estimate_completeness(sections: dict[str, str]) -> dict:
    filled = [v for v in sections.values() if len(v.strip()) > 40]
    total_chars = sum(len(v) for v in sections.values())
    avg_len = (total_chars / max(len(sections), 1))
    score = min(1.0, (len(filled) / max(len(sections), 1)) * 0.7 + min(total_chars / 12000, 1.0) * 0.3)
    warnings = []
    if total_chars < 3000:
        warnings.append("Lebensroman ist wahrscheinlich zu kurz für ein stabiles Echo.")
    if len(filled) < 10:
        warnings.append("Zu wenige ausgefüllte Abschnitte.")
    return {"num_sections": len(sections), "filled_sections": len(filled), "total_chars": total_chars,
            "avg_section_length": round(avg_len, 2), "score": round(score, 3), "warnings": warnings}


def extract_style_markers(text: str) -> dict:
    words = re.findall(r"[\wäöüÄÖÜß-]+", text.lower())
    stop = {"und", "oder", "aber", "ich", "der", "die", "das", "ein", "eine", "zu", "in", "mit", "ist", "war", "von"}
    freq: dict[str, int] = {}
    for w in words:
        if len(w) < 4 or w in stop:
            continue
        freq[w] = freq.get(w, 0) + 1
    common = sorted(freq.items(), key=lambda x: x[1], reverse=True)[:12]
    sentences = [s.strip() for s in re.split(r"[.!?]+", text) if s.strip()]
    avg_sentence = sum(len(s.split()) for s in sentences) / max(len(sentences), 1)
    ich_count = len(re.findall(r"\bich\b", text.lower()))
    question_ratio = text.count("?") / max(len(sentences), 1)
    metaphors = [s[:120] for s in sentences if any(k in s.lower() for k in ["wie", "als ob", "fühlt sich an", "resonanz", "kompass"])][:6]
    return {"common_terms": [k for k, _ in common], "avg_sentence_length": round(avg_sentence, 2),
            "ich_ratio": round(ich_count / max(len(words), 1), 4), "question_ratio": round(question_ratio, 4),
            "metaphor_candidates": metaphors, "recurring_themes": [k for k, v in common if v >= 2][:8]}


def extract_candidate_memory_items(text: str) -> list[dict]:
    triggers = ["ich bin", "mir ist wichtig", "ich glaube", "ich habe gelernt", "ich erinnere mich", "ich arbeite", "ich liebe", "ich fürchte", "ich hoffe", "ich lehne ab", "ich will"]
    sentences = [s.strip() for s in re.split(r"[\n.!?]+", text) if s.strip()]
    out = []
    for s in sentences:
        lower = s.lower()
        if any(t in lower for t in triggers):
            out.append({"content": s[:240], "trigger": next(t for t in triggers if t in lower)})
    return out


def enhance_candidates_with_llm(text: str, fallback: list[dict]) -> list[dict]:
    if not is_openai_available():
        return fallback
    system = "Extrahiere bis zu 8 kurze biografische Memory-Kandidaten als JSON-Liste mit Feldern content und trigger. Max 240 Zeichen, keine langen Kopien."
    out = generate_text(system, text[:6000], model="gpt-4.1-mini")
    if not out:
        return fallback
    try:
        data = json.loads(out)
        cleaned = []
        for row in data[:8]:
            content = str(row.get("content", "")).strip()[:240]
            if content:
                cleaned.append({"content": content, "trigger": str(row.get("trigger", "llm"))})
        return cleaned or fallback
    except Exception:
        return fallback


def extract_identity_profile(sections: dict[str, str]) -> dict:
    return {
        "who_i_am": sections.get("1. Wer ich bin", "")[:600],
        "values": sections.get("13. Werte und Überzeugungen", "")[:600],
        "rejections": sections.get("14. Dinge, die ich ablehne", "")[:600],
        "style": sections.get("16. Mein Schreib- und Sprechstil", "")[:600],
        "never_claim": sections.get("26. Was mein Echo niemals behaupten darf", "")[:900],
        "help_scope": sections.get("27. Wobei mein Echo helfen soll", "")[:600],
        "no_help_scope": sections.get("28. Wobei mein Echo nicht helfen soll", "")[:600],
    }
