"""Fake-news / fact corrector — owned by Mave.

Compares RAG (PDFs) vs web search; flags contradictions, weak claims, missing info.
"""

from __future__ import annotations

from app.llm import chat_json
from app.schemas import Claim, Conflict, DocumentJob, MissingInfo

SYSTEM = """Tu es le Fact-Checker de DocAgent (anti fake-news / authentification d'archives).
Tu compares les preuves RAG (PDF) et les résultats web.

Réponds UNIQUEMENT en JSON valide:
{
  "claims": [
    {
      "id": "c1",
      "event_date": "2015" | null,
      "statement": "fait clair en français simple",
      "confidence": "high" | "medium" | "low",
      "sources": ["fichier.pdf", "https://..."]
    }
  ],
  "conflicts": [
    {
      "id": "x1",
      "type": "contradiction",
      "message": "explication courte du conflit",
      "sources": ["...", "..."]
    }
  ],
  "missing": [
    { "id": "m1", "message": "info manquante utile" }
  ]
}

Règles:
- Ne invente pas de faits hors sources fournies.
- confidence=high seulement si RAG et/ou web soutiennent clairement.
- Signale contradictions de dates/chiffres/lieux entre sources.
- missing: dates, lieux, acteurs absents mais utiles pour un cartel musée.
- Max 6 claims, 4 conflicts, 4 missing.
- Français simple.
"""


async def run(job: DocumentJob) -> tuple[list[Claim], list[Conflict], list[MissingInfo]]:
    payload = _evidence_blob(job)

    try:
        data = await chat_json(
            [
                {"role": "system", "content": SYSTEM},
                {
                    "role": "user",
                    "content": (
                        f"Question: {job.query or '(aucune)'}\n\n"
                        f"Preuves:\n{payload}"
                    ),
                },
            ]
        )
        if isinstance(data, dict) and not data.get("stub"):
            claims = _parse_claims(data.get("claims"))
            conflicts = _parse_conflicts(data.get("conflicts"))
            missing = _parse_missing(data.get("missing"))
            if claims or conflicts or missing:
                return claims, conflicts, missing
    except Exception:
        pass

    return _heuristic_factcheck(job)


def _evidence_blob(job: DocumentJob) -> str:
    lines: list[str] = []
    if job.source_text:
        lines.append(f"[TEXTE UTILISATEUR]\n{job.source_text[:2500]}")
    lines.append("\n[RAG]")
    for i, h in enumerate(job.rag_hits[:6], 1):
        lines.append(f"{i}. ({h.source} p.{h.page}) {h.text[:350]}")
    lines.append("\n[WEB]")
    for i, h in enumerate(job.web_hits[:6], 1):
        lines.append(f"{i}. {h.title} | {h.url}\n   {h.snippet[:350]}")
    if job.analysis:
        lines.append(f"\n[ANALYSE] langue={job.analysis.language}")
        lines.append("outline: " + "; ".join(job.analysis.outline[:6]))
        lines.append("entities: " + ", ".join(job.analysis.entities[:10]))
    return "\n".join(lines)[:9000]


def _parse_claims(raw: object) -> list[Claim]:
    if not isinstance(raw, list):
        return []
    out: list[Claim] = []
    for i, item in enumerate(raw[:6], 1):
        if not isinstance(item, dict):
            continue
        statement = str(item.get("statement") or "").strip()
        if not statement:
            continue
        conf = str(item.get("confidence") or "medium").lower()
        if conf not in {"high", "medium", "low"}:
            conf = "medium"
        sources = item.get("sources") if isinstance(item.get("sources"), list) else []
        out.append(
            Claim(
                id=str(item.get("id") or f"c{i}"),
                event_date=(str(item["event_date"]) if item.get("event_date") else None),
                statement=statement,
                confidence=conf,
                sources=[str(s) for s in sources if str(s).strip()],
            )
        )
    return out


def _parse_conflicts(raw: object) -> list[Conflict]:
    if not isinstance(raw, list):
        return []
    out: list[Conflict] = []
    for i, item in enumerate(raw[:4], 1):
        if not isinstance(item, dict):
            continue
        message = str(item.get("message") or "").strip()
        if not message:
            continue
        sources = item.get("sources") if isinstance(item.get("sources"), list) else []
        out.append(
            Conflict(
                id=str(item.get("id") or f"x{i}"),
                type=str(item.get("type") or "contradiction"),
                message=message,
                sources=[str(s) for s in sources if str(s).strip()],
            )
        )
    return out


def _parse_missing(raw: object) -> list[MissingInfo]:
    if not isinstance(raw, list):
        return []
    out: list[MissingInfo] = []
    for i, item in enumerate(raw[:4], 1):
        if not isinstance(item, dict):
            continue
        message = str(item.get("message") or "").strip()
        if not message:
            continue
        out.append(MissingInfo(id=str(item.get("id") or f"m{i}"), message=message))
    return out


def _heuristic_factcheck(
    job: DocumentJob,
) -> tuple[list[Claim], list[Conflict], list[MissingInfo]]:
    """Works without LLM key — still useful for demo."""
    claims: list[Claim] = []
    for i, hit in enumerate(job.rag_hits[:4], 1):
        if hit.source in {"empty_index", "stub.md"}:
            continue
        statement = _clean_claim_text(hit.text)
        if not statement:
            continue
        claims.append(
            Claim(
                id=f"c{i}",
                event_date=_guess_year(hit.text),
                statement=statement,
                confidence="medium" if job.web_hits else "low",
                sources=[hit.source] + ([job.web_hits[0].url] if job.web_hits else []),
            )
        )

    conflicts: list[Conflict] = []
    if job.rag_hits and job.web_hits:
        conflicts.append(
            Conflict(
                id="x1",
                type="needs_review",
                message=(
                    "Vérifier l'alignement entre l'archive RAG et la source web "
                    f"«{job.web_hits[0].title}» (dates / chiffres éventuels)."
                ),
                sources=[job.rag_hits[0].source, job.web_hits[0].url],
            )
        )

    missing: list[MissingInfo] = []
    blob = " ".join(c.statement for c in claims) + " " + (job.query or "")
    if not any(ch.isdigit() for ch in blob):
        missing.append(
            MissingInfo(id="m1", message="Aucune date claire trouvée pour le cartel.")
        )
    if "europe" not in blob.lower() and "france" not in blob.lower():
        missing.append(
            MissingInfo(id="m2", message="Le lieu / pays n'est pas toujours précisé.")
        )
    if not claims:
        missing.append(
            MissingInfo(
                id="m3",
                message="Peu de preuves RAG — uploader un PDF ou enrichir le texte source.",
            )
        )

    if not claims and job.query:
        claims.append(
            Claim(
                id="c1",
                event_date=None,
                statement=f"Sujet à authentifier: {job.query}",
                confidence="low",
                sources=[],
            )
        )

    return claims, conflicts, missing


def _guess_year(text: str) -> str | None:
    import re

    m = re.search(r"\b(20\d{2}|19\d{2})\b", text or "")
    return m.group(1) if m else None


def _clean_claim_text(text: str) -> str:
    lines = [ln.strip(" #-*>") for ln in (text or "").splitlines() if ln.strip()]
    # Skip pure titles like "Exemples d'événements..."
    useful = [ln for ln in lines if len(ln) > 40 or any(ch.isdigit() for ch in ln)]
    blob = " ".join(useful or lines).strip()
    return blob[:220]
