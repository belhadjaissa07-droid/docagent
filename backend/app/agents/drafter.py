"""Drafter agent — owned by Emna.

Turns verified claims into a simple structured museum cartel / report.
"""

from __future__ import annotations

from app.llm import chat_json
from app.schemas import DocumentJob, Draft, EventItem

SYSTEM = """Tu es le Drafter de DocAgent (cartels de musée, public large).
À partir des claims authentifiées, écris une synthèse STRUCTURÉE.

JSON uniquement:
{
  "title": "titre court",
  "summary": "2-3 phrases très simples",
  "events": [
    {
      "date": "2015" | null,
      "title": "titre événement",
      "text": "1-2 phrases simples",
      "sources": ["..."]
    }
  ]
}

Règles:
- Français simple (niveau collège), phrases courtes.
- Pas de jargon.
- Max 6 événements.
- Ne pas inventer hors claims fournies.
"""


async def run(job: DocumentJob) -> Draft:
    if not job.claims and not job.rag_hits and not job.source_text:
        return Draft(
            title=job.query or "Synthèse documentaire",
            summary="Pas encore assez d'éléments pour un cartel.",
            events=[],
        )

    try:
        data = await chat_json(
            [
                {"role": "system", "content": SYSTEM},
                {"role": "user", "content": _draft_payload(job)},
            ]
        )
        if isinstance(data, dict) and not data.get("stub"):
            events = _parse_events(data.get("events"))
            title = str(data.get("title") or job.query or "Synthèse").strip()
            summary = str(data.get("summary") or "").strip()
            if events or summary:
                return Draft(title=title, summary=summary, events=events)
    except Exception:
        pass

    return _heuristic_draft(job)


def _draft_payload(job: DocumentJob) -> str:
    lines = [f"Question: {job.query or '(aucune)'}", "", "Claims:"]
    for c in job.claims[:8]:
        lines.append(
            f"- [{c.id}] date={c.event_date} conf={c.confidence} :: {c.statement} "
            f"(sources: {', '.join(c.sources[:3])})"
        )
    if job.conflicts:
        lines.append("\nConflits à mentionner prudemment:")
        for x in job.conflicts[:3]:
            lines.append(f"- {x.message}")
    return "\n".join(lines)[:7000]


def _parse_events(raw: object) -> list[EventItem]:
    if not isinstance(raw, list):
        return []
    out: list[EventItem] = []
    for item in raw[:6]:
        if not isinstance(item, dict):
            continue
        title = str(item.get("title") or "").strip()
        text = str(item.get("text") or "").strip()
        if not title and not text:
            continue
        sources = item.get("sources") if isinstance(item.get("sources"), list) else []
        out.append(
            EventItem(
                date=(str(item["date"]) if item.get("date") else None),
                title=title or "Événement",
                text=text,
                sources=[str(s) for s in sources if str(s).strip()],
            )
        )
    return out


def _heuristic_draft(job: DocumentJob) -> Draft:
    events = [
        EventItem(
            date=c.event_date,
            title=(c.statement[:48] + "…") if len(c.statement) > 48 else c.statement,
            text=c.statement,
            sources=c.sources,
        )
        for c in job.claims[:6]
    ]
    if not events and job.rag_hits:
        for h in job.rag_hits[:4]:
            if h.source in {"empty_index", "stub.md"}:
                continue
            events.append(
                EventItem(
                    date=None,
                    title=h.source,
                    text=h.text[:220],
                    sources=[h.source],
                )
            )

    title = job.query or "Parcours d'exposition"
    if events:
        summary = f"Voici {len(events)} point(s) clés, écrits simplement pour le public."
    else:
        summary = "Brouillon vide — ajouter des archives ou lancer la vérification."

    return Draft(title=title, summary=summary, events=events)
