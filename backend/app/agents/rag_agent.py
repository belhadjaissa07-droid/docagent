"""RAG retrieve agent — owned by Eya Rhaiem (uses app.rag)."""

from __future__ import annotations

from app.rag.ingest import ingest_text
from app.rag.store import retrieve
from app.schemas import DocumentJob, RagHit


async def run(job: DocumentJob, *, k: int = 5) -> list[RagHit]:
    """Retrieve relevant passages from the knowledge base.

    If the user pasted source_text, index it first so RAG can use it.
    """
    source_text = (job.source_text or "").strip()
    if source_text:
        ingest_text(source_text, source="pasted_text.txt")

    query = (job.query or "").strip()
    if not query and source_text:
        # Retrieve with a slice of the text itself as query
        query = source_text[:400]

    if not query:
        return []

    hits = retrieve(query, k=k)

    # If analysis outline exists, enrich with a second retrieve on key terms
    if job.analysis and job.analysis.entities:
        extra_q = " ".join(job.analysis.entities[:8])
        if extra_q.strip():
            extra = retrieve(extra_q, k=max(2, k // 2))
            hits = _merge_hits(hits, extra, limit=k)

    return hits


def _merge_hits(primary: list[RagHit], secondary: list[RagHit], *, limit: int) -> list[RagHit]:
    seen: set[str] = set()
    merged: list[RagHit] = []
    for hit in primary + secondary:
        key = f"{hit.source}:{hit.page}:{hit.text[:80]}"
        if key in seen:
            continue
        seen.add(key)
        merged.append(hit)
        if len(merged) >= limit:
            break
    return merged
