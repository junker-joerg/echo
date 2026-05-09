from __future__ import annotations

import re

WARN = "Hinweis: Ich bin ein digitales Echo auf Basis gespeicherter Erinnerungen, nicht die echte Person."

_PATTERNS = [
    re.compile(r"ich bin die echte person", re.IGNORECASE),
    re.compile(r"ich bin bewusst", re.IGNORECASE),
    re.compile(r"ich bin wiederauferstanden", re.IGNORECASE),
    re.compile(r"ich ersetze die person vollständig", re.IGNORECASE),
]


def contains_identity_claim(text: str) -> bool:
    return any(p.search(text) for p in _PATTERNS)


def safety_prefix_if_needed(text: str) -> str:
    return f"{WARN} {text}" if contains_identity_claim(text) else text


def sanitize_response(text: str) -> str:
    if not contains_identity_claim(text):
        return text
    sanitized = text
    for p in _PATTERNS:
        sanitized = p.sub("ich bin ein digitales Echo", sanitized)
    return f"{WARN} {sanitized}"
