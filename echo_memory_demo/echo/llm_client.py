from __future__ import annotations

import os


def is_openai_available() -> bool:
    api_key = os.getenv("OPENAI_API_KEY", "").strip()
    if not api_key:
        return False
    try:
        import openai  # noqa: F401
    except Exception:
        return False
    return True


def get_openai_status() -> str:
    key_set = bool(os.getenv("OPENAI_API_KEY", "").strip())
    try:
        import openai  # noqa: F401
        lib = True
    except Exception:
        lib = False
    mode = "OpenAI" if (key_set and lib) else "Offline"
    return (
        f"OpenAI Library vorhanden: {'ja' if lib else 'nein'}\n"
        f"OPENAI_API_KEY gesetzt: {'ja' if key_set else 'nein'}\n"
        f"Aktiver Modus: {mode}\n"
        "Verwendetes Modell: gpt-4.1-mini"
    )


def generate_text(system_prompt: str, user_prompt: str, model: str = "gpt-4.1-mini") -> str | None:
    if not is_openai_available():
        return None
    try:
        from openai import OpenAI

        client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))
        resp = client.responses.create(
            model=model,
            input=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt},
            ],
            timeout=20,
        )
        return (resp.output_text or "").strip() or None
    except Exception:
        return None
