"""Rédaction corrector (Reviewer) — owned by Emna.

Modes: correct / reformulate / simplify → edits[] for UI diff-before-validate.
"""

from __future__ import annotations

from app.llm import chat_json
from app.schemas import DocumentJob, EditOp, EventItem, FinalDoc, UserIntent

SYSTEM = """Tu es le Reviewer / correcteur de rédaction de DocAgent.
Tu améliores le brouillon selon le mode demandé.

JSON uniquement:
{
  "title": "...",
  "summary": "...",
  "events": [
    {"date": "..." | null, "title": "...", "text": "...", "sources": []}
  ],
  "edits": [
    {
      "id": "e1",
      "type": "replace",
      "before": "texte avant",
      "after": "texte après",
      "rationale": "correction|reformulation|simplification"
    }
  ]
}

Règles:
- Français simple, phrases courtes.
- Toujours proposer 1 à 5 edits concrets (before/after).
- Garder le sens des faits.
- Mode correct: orthographe/grammaire/style.
- Mode reformulate: autre formulation claire.
- Mode simplify: mots encore plus simples.
- full_pipeline/summarize/verify: polish + simplify léger.
"""


async def run(job: DocumentJob) -> tuple[FinalDoc, list[EditOp]]:
    mode = _mode_label(job.user_intent)
    draft = job.draft

    try:
        data = await chat_json(
            [
                {"role": "system", "content": SYSTEM},
                {
                    "role": "user",
                    "content": (
                        f"Mode: {mode}\n"
                        f"Titre: {draft.title if draft else ''}\n"
                        f"Résumé: {draft.summary if draft else ''}\n"
                        f"Événements: {_events_blob(draft.events if draft else [])}\n"
                        f"Texte source (si correction ciblée):\n{(job.source_text or '')[:3000]}"
                    ),
                },
            ]
        )
        if isinstance(data, dict) and not data.get("stub"):
            edits = _parse_edits(data.get("edits"), default_rationale=mode)
            title = str(data.get("title") or (draft.title if draft else "Document")).strip()
            summary = str(data.get("summary") or (draft.summary if draft else "")).strip()
            events = _parse_events(data.get("events")) or (draft.events if draft else [])
            if not edits:
                edits = _fallback_edits(draft.summary if draft else "", summary, mode)
            final = FinalDoc(
                title=title,
                summary=summary,
                events=events,
                markdown=_to_markdown(title, summary, events),
                accepted_edit_ids=[],
            )
            return final, edits
    except Exception:
        pass

    return _heuristic_review(job, mode)


def _mode_label(intent: UserIntent) -> str:
    mapping = {
        UserIntent.correct: "correct",
        UserIntent.reformulate: "reformulate",
        UserIntent.simplify: "simplify",
        UserIntent.summarize: "simplify",
        UserIntent.full_pipeline: "simplify",
        UserIntent.verify: "correct",
    }
    return mapping.get(intent, "simplify")


def _events_blob(events: list[EventItem]) -> str:
    lines = []
    for ev in events[:8]:
        lines.append(f"- {ev.date or '?'} | {ev.title}: {ev.text}")
    return "\n".join(lines) or "(aucun)"


def _parse_events(raw: object) -> list[EventItem]:
    if not isinstance(raw, list):
        return []
    out: list[EventItem] = []
    for item in raw[:8]:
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


def _parse_edits(raw: object, *, default_rationale: str) -> list[EditOp]:
    if not isinstance(raw, list):
        return []
    out: list[EditOp] = []
    for i, item in enumerate(raw[:5], 1):
        if not isinstance(item, dict):
            continue
        before = str(item.get("before") or "").strip()
        after = str(item.get("after") or "").strip()
        if not before or not after or before == after:
            continue
        out.append(
            EditOp(
                id=str(item.get("id") or f"e{i}"),
                type=str(item.get("type") or "replace"),
                before=before,
                after=after,
                rationale=str(item.get("rationale") or default_rationale),
            )
        )
    return out


def _fallback_edits(before: str, after: str, mode: str) -> list[EditOp]:
    before = (before or "").strip() or "(vide)"
    after = (after or "").strip() or before
    if before == after:
        after = after.replace("  ", " ").strip()
        if mode == "simplify" and after:
            after = after.replace("Néanmoins", "Mais").replace("cependant", "mais")
    if before == after:
        return []
    return [
        EditOp(
            id="e1",
            type="replace",
            before=before,
            after=after,
            rationale=mode,
        )
    ]


def _heuristic_review(job: DocumentJob, mode: str) -> tuple[FinalDoc, list[EditOp]]:
    draft = job.draft
    title = draft.title if draft else (job.query or "Document")
    before = (draft.summary if draft else job.source_text or "").strip()
    after = before

    if mode == "simplify":
        after = (
            before.replace("Néanmoins", "Mais")
            .replace("néanmoins", "mais")
            .replace("cependant", "mais")
            .replace("ainsi", "donc")
            .replace("permettent de", "aident à")
        )
        after = " ".join(after.split())
        if after == before and before:
            after = before.replace("  ", " ").strip()
            if after == before:
                after = f"Version simple: {before}"
    elif mode == "reformulate":
        cleaned = " ".join(before.split())
        after = f"En d'autres termes: {cleaned}" if cleaned else "Texte reformulé."
    else:  # correct
        after = " ".join(before.replace(" ,", ",").split())
        if after and after[0].islower():
            after = after[0].upper() + after[1:]
        if after == before and before:
            after = before.strip() + "."

    events = list(draft.events) if draft else []
    # Light cleanup on event texts
    cleaned_events: list[EventItem] = []
    for ev in events:
        text = ev.text.replace("  ", " ").strip()
        cleaned_events.append(
            EventItem(date=ev.date, title=ev.title, text=text, sources=ev.sources)
        )

    edits = _fallback_edits(before or "(vide)", after or "Texte final simple.", mode)
    final = FinalDoc(
        title=title,
        summary=after or "Texte final simple et lisible.",
        events=cleaned_events,
        markdown=_to_markdown(title, after or "", cleaned_events),
        accepted_edit_ids=[],
    )
    return final, edits


def _to_markdown(title: str, summary: str, events: list[EventItem]) -> str:
    lines = [f"# {title}", "", summary, "", "## Événements clés", ""]
    for ev in events:
        date = f"**{ev.date}** — " if ev.date else ""
        lines.append(f"- {date}**{ev.title}**: {ev.text}")
    return "\n".join(lines)
