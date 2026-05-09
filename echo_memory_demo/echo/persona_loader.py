"""Lädt Persona-Textdateien."""

from pathlib import Path


def load_persona(path: str | Path) -> str:
    return Path(path).read_text(encoding="utf-8").strip()
