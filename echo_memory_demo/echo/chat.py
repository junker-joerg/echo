from __future__ import annotations

from pathlib import Path

from .llm_client import generate_text, is_openai_available
from .memory_reflection import extract_memories_from_turn
from .memory_retrieval import retrieve
from .memory_store import MemoryStore
from .safety import sanitize_response
from .skill_builder import load_skill_md


def build_prompt(persona: str, relevant_memories: list[str], user_input: str) -> str:
    memory_block = "\n".join(f"- {m}" for m in relevant_memories[:5]) if relevant_memories else "- Keine relevanten Erinnerungen"
    return f"Persona:\n{persona}\n\nMemories:\n{memory_block}\n\nFrage:\n{user_input}"


def build_system_prompt(persona: str, skill_text: str, relevant_memories: list[str]) -> str:
    mem = "\n".join(f"- {m}" for m in relevant_memories[:5]) if relevant_memories else "- Keine"
    return (
        "Du bist ein digitales E1-Echo, nicht die echte Person. "
        "Behaupte niemals echte Identität oder Bewusstsein.\n\n"
        f"Persona:\n{persona}\n\n"
        f"Skill:\n{skill_text[:2500]}\n\n"
        f"Relevante Memories:\n{mem}\n"
    )


def local_echo_response(persona: str, relevant_memories: list[str], user_input: str, skill_text: str = "") -> str:
    if relevant_memories:
        msg = f"Ich antworte als E1-Echo. Relevante Erinnerungen: {' | '.join(relevant_memories[:3])}."
    else:
        msg = "Ich habe dazu keine klare gespeicherte Erinnerung und antworte mit Unsicherheit."
    if skill_text:
        msg += " Steuerung durch aktuelles Skill-Profil aktiv."
    msg += f" Fragebezug: {user_input}"
    return sanitize_response(msg)


def chat_loop(store: MemoryStore, persona: str, skill_path: str | None = None) -> None:
    skill_text = ""
    if skill_path and Path(skill_path).exists():
        skill_text = load_skill_md(skill_path)
    openai_mode = is_openai_available()
    if not openai_mode:
        print("OpenAI nicht verfügbar, lokaler Offline-Modus aktiv.")
    print("E1-Echo Chat. 'exit' beendet.")

    while True:
        user = input("Du> ").strip()
        if user.lower() in {"exit", "quit"}:
            print("Echo> Bis bald.")
            break
        memories = store.list_memories(limit=500)
        relevant = [m.content for m, _ in retrieve(user, memories, top_k=5)]

        if openai_mode:
            system_prompt = build_system_prompt(persona, skill_text, relevant)
            llm_text = generate_text(system_prompt, user, model="gpt-4.1-mini")
            reply = sanitize_response(llm_text) if llm_text else local_echo_response(persona, relevant, user, skill_text)
        else:
            reply = local_echo_response(persona, relevant, user, skill_text)

        print("Echo>", reply)

        for candidate in extract_memories_from_turn(user, reply, memories):
            store.add_memory(candidate)
