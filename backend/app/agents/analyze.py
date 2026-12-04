"""AnalyzeAgent — owned by Eya Rhaiem.

Understands structure & meaning of the document / query (challenge: analyser).
"""

from __future__ import annotations

import re

from app.llm import chat_json
from app.schemas import Analysis, DocumentJob

SYSTEM = """Tu es l'agent Analyze de DocAgent (musée d'archives 2006–2026).
Analyse le texte fourni. Réponds UNIQUEMENT en JSON valide avec exactement:
{
  "language": "fr" | "en" | "other",
  "outline": ["section 1", "section 2", "..."],
  "entities": ["personne/lieu/événement/date", "..."]
}
Règles:
- outline: 3 à 8 points max, phrases courtes
- entities: noms propres, dates, lieux, événements (max 15)
- language: langue dominante du texte
- Pas de markdown, pas de commentaire hors JSON
"""


async def run(job: DocumentJob) -> Analysis:
    text = (job.source_text or "").strip()
    query = (job.query or "").strip()
    corpus = text if text else query

    if not corpus:
        return Analysis(language="fr", outline=[], entities=[])

    # Prefer LLM; fall back to heuristics if no key / parse fail
    try:
        data = await chat_json(
            [
                {"role": "system", "content": SYSTEM},
                {
                    "role": "user",
                    "content": (
                        f"Question utilisateur: {query or '(aucune)'}\n\n"
                        f"Texte à analyser (tronqué si long):\n{corpus[:6000]}"
                    ),
                },
            ]
        )
        if isinstance(data, dict) and not data.get("stub"):
            return Analysis(
                language=str(data.get("language") or _detect_language(corpus)),
                outline=_as_str_list(data.get("outline"))[:8],
                entities=_as_str_list(data.get("entities"))[:15],
            )
    except Exception:
        pass

    return _heuristic_analysis(corpus, query)


def _as_str_list(value: object) -> list[str]:
    if not isinstance(value, list):
        return []
    return [str(v).strip() for v in value if str(v).strip()]


def _detect_language(text: str) -> str:
    sample = text.lower()
    fr_markers = [" le ", " la ", " les ", " des ", " une ", " est ", " dans ", " pour "]
    en_markers = [" the ", " and ", " of ", " to ", " in ", " for ", " is "]
    fr = sum(1 for m in fr_markers if m in f" {sample} ")
    en = sum(1 for m in en_markers if m in f" {sample} ")
    if fr >= en and fr > 0:
        return "fr"
    if en > fr:
        return "en"
    return "fr"


def _heuristic_analysis(text: str, query: str) -> Analysis:
    """Offline / no-API fallback so the pipeline never blocks."""
    language = _detect_language(text)
    # Split on headings / paragraphs
    parts = [p.strip() for p in re.split(r"\n{2,}|\n(?=#)", text) if p.strip()]
    outline: list[str] = []
    for part in parts[:8]:
        line = part.split("\n", 1)[0].strip(" #*-")
        if line:
            outline.append(line[:80])
    if not outline and query:
        outline = [f"Répondre à: {query[:80]}", "Faits principaux", "Synthèse"]

    # Rough entities: Capitalized words / years
    years = re.findall(r"\b(20\d{2}|19\d{2})\b", text)
    caps = re.findall(r"\b([A-ZÀÂÄÉÈÊËÎÏÔÙÛÜÇ][\wÀ-ÿ'-]{2,})\b", text)
    entities: list[str] = []
    for item in years + caps:
        if item not in entities:
            entities.append(item)
        if len(entities) >= 15:
            break

    return Analysis(language=language, outline=outline[:8], entities=entities)
