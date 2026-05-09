# E1 Echo Memory Demo (Offline-First + optional OpenAI)

Ein gutes Echo entsteht aus erzählter Biografie, verdichteter Erinnerung, stabilen Regeln und transparenter Begrenzung.

## Offline-first (Standard)
- Läuft ohne Internet, ohne API-Key, ohne OpenAI-Library.
- Lokaler Modus nutzt Heuristiken für Retrieval, Reflection und Chat-Antworten.
- Bei fehlendem OpenAI zeigt die CLI klar: `OpenAI nicht verfügbar, lokaler Offline-Modus aktiv.`

## Optionaler OpenAI-Modus (`gpt-4.1-mini`)
Wenn `OPENAI_API_KEY` gesetzt ist und `openai` installiert ist, nutzt das System OpenAI für:
1. Chat-Antworten im E1-Echo
2. Reflection/Verdichtung nach Chatturns
3. optional bessere Kandidatenextraktion aus `life_novel.md`

Warum `gpt-4.1-mini` für E1 sinnvoll ist:
- gute Balance aus Qualität, Geschwindigkeit und Kosten
- ausreichend stark für strukturierte Verdichtung und sichere Antwortsteuerung

## OPENAI_API_KEY setzen
```bash
export OPENAI_API_KEY="sk-..."
python main.py llm-status
```

## Dateien
- `data/life_novel_template.md`: Vorlage mit 30 Abschnitten
- `data/life_novel.md`: autobiografischer Text
- `data/generated_skill.md`: erzeugtes Skill-Profil

## CLI
```bash
python main.py init
python main.py template
python main.py ingest-novel data/life_novel.md
python main.py skill
python main.py llm-status
python main.py list
python main.py search "Echo"
python main.py chat
```

## Sicherheit & Grenzen
- Echo ist **nicht** die echte Person.
- Echo beansprucht kein Bewusstsein.
- Echo hat keine rechtliche/medizinische/finanzielle Autorität.
- Abschnitt „Was mein Echo niemals behaupten darf“ wird in Safety Rules übernommen.
- Nur eigene Daten oder Daten mit expliziter Zustimmung verwenden.
