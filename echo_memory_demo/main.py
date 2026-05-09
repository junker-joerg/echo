from __future__ import annotations

import argparse
from pathlib import Path
from uuid import uuid4

from echo.chat import chat_loop
from echo.life_novel_parser import (
    estimate_completeness,
    enhance_candidates_with_llm,
    extract_candidate_memory_items,
    extract_identity_profile,
    extract_style_markers,
    load_life_novel,
    split_sections,
)
from echo.llm_client import get_openai_status, is_openai_available
from echo.memory_retrieval import retrieve
from echo.memory_schema import MemoryItem, MemorySource, MemoryType, now_iso
from echo.memory_store import MemoryStore
from echo.persona_loader import load_persona
from echo.skill_builder import (
    build_default_safety_rules,
    build_memory_summary,
    build_skill_md,
    load_skill_md,
    save_skill_md,
)

BASE = Path(__file__).parent
DATA = BASE / "data"
STORE = MemoryStore(BASE / "echo_memory.db")


def write_template() -> None:
    src = DATA / "life_novel_template.md"
    print(f"Vorlage vorhanden: {src}")


def ingest_novel(path: str) -> None:
    text = load_life_novel(path)
    sections = split_sections(text)
    report = estimate_completeness(sections)
    style = extract_style_markers(text)
    profile = extract_identity_profile(sections)
    base_candidates = extract_candidate_memory_items(text)
    candidates = enhance_candidates_with_llm(text, base_candidates)

    created = 0
    for c in candidates:
        content = c["content"][:240]
        lower = content.lower()
        mtype = MemoryType.semantic
        importance = 0.6
        conf = 0.8
        topic = "Lebensroman"
        if any(k in lower for k in ["wichtig", "glaube", "wert"]):
            mtype = MemoryType.semantic
            importance = 0.9 if "wichtig" in lower else 0.75
            conf = 0.9 if "mir ist wichtig" in lower else 0.8
            topic = "Werte"
        elif any(k in lower for k in ["erinnere", "gelernt", "arbeite"]):
            mtype = MemoryType.episodic
            importance = 0.75
            topic = "Ereignis"
        elif any(k in lower for k in ["familie", "freund", "beziehung", "menschen"]):
            mtype = MemoryType.relational
            topic = "Beziehungen"
        elif any(k in lower for k in ["fürchte", "hoffe", "angst", "liebe"]):
            mtype = MemoryType.emotional
            topic = "Emotion"

        now = now_iso()
        item = MemoryItem(
            id=f"novel_{uuid4().hex[:10]}", type=mtype, content=content, topic=topic,
            entities=["Nutzer"], importance=importance, confidence=conf,
            created_at=now, updated_at=now, source=MemorySource.manual,
            tags=["life_novel"], metadata={"origin": "life_novel", "trigger": c.get("trigger", "")}
        )
        STORE.add_memory(item)
        created += 1

    memories = STORE.list_memories(limit=2000)
    safety = build_default_safety_rules()
    if profile.get("never_claim", "").strip():
        safety.append(profile["never_claim"].strip())
    skill = build_skill_md(profile, style, safety, build_memory_summary(memories))
    skill_path = DATA / "generated_skill.md"
    save_skill_md(skill, str(skill_path))

    print(f"Abschnitte: {report['num_sections']}, gefüllt: {report['filled_sections']}, score: {report['score']}")
    print(f"Erzeugte Memories: {created}")
    if report["warnings"]:
        print("Warnungen:")
        for w in report["warnings"]:
            print("-", w)
    print(f"Skill-Datei: {skill_path}")


def main() -> None:
    STORE.init_db()
    p = argparse.ArgumentParser()
    sub = p.add_subparsers(dest="cmd", required=True)
    sub.add_parser("init")
    sub.add_parser("template")
    ing = sub.add_parser("ingest-novel")
    ing.add_argument("path")
    sub.add_parser("skill")
    sub.add_parser("list")
    s = sub.add_parser("search")
    s.add_argument("query")
    c = sub.add_parser("chat")
    sub.add_parser("llm-status")
    args = p.parse_args()

    if args.cmd == "init":
        count = STORE.load_seed_file(DATA / "seed_memory.json")
        print(f"Init OK. {count} Seed-Memories geladen.")
    elif args.cmd == "template":
        write_template()
    elif args.cmd == "ingest-novel":
        ingest_novel(args.path)
    elif args.cmd == "skill":
        path = DATA / "generated_skill.md"
        if path.exists():
            content = load_skill_md(str(path))
            print(f"Skill: {path}\n{content[:600]}")
        else:
            print("Kein generated_skill.md vorhanden.")
    elif args.cmd == "list":
        for m in STORE.list_memories(limit=200):
            print(f"{m.id} | {m.type.value} | {m.topic} | {m.content}")
    elif args.cmd == "search":
        for m, score in retrieve(args.query, STORE.list_memories(limit=500), top_k=8):
            print(f"[{score:.3f}] {m.type.value}/{m.topic}: {m.content}")
    elif args.cmd == "chat":
        if not is_openai_available():
            print("OpenAI nicht verfügbar, lokaler Offline-Modus aktiv.")
        chat_loop(STORE, load_persona(DATA / "sample_persona.txt"), str(DATA / "generated_skill.md"))
    elif args.cmd == "llm-status":
        print(get_openai_status())


if __name__ == "__main__":
    main()
