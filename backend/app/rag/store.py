"""Chroma vector store — owned by Eya Rhaiem."""

from __future__ import annotations

from functools import lru_cache
from pathlib import Path
from uuid import uuid4

import chromadb
from chromadb.config import Settings as ChromaSettings

from app.config import get_settings
from app.schemas import RagHit

COLLECTION = "docagent_history"


@lru_cache
def _client() -> chromadb.ClientAPI:
    settings = get_settings()
    path = Path(settings.rag_data_dir)
    path.mkdir(parents=True, exist_ok=True)
    return chromadb.PersistentClient(
        path=str(path),
        settings=ChromaSettings(anonymized_telemetry=False),
    )


def _collection():
    return _client().get_or_create_collection(
        name=COLLECTION,
        metadata={"hnsw:space": "cosine"},
    )


def collection_count() -> int:
    try:
        return int(_collection().count())
    except Exception:
        return 0


def upsert_chunks(*, source: str, chunks: list[dict]) -> int:
    if not chunks:
        return 0
    col = _collection()
    ids = [f"{source}-{uuid4().hex[:12]}" for _ in chunks]
    documents = [c["text"] for c in chunks]
    metadatas = [
        {
            "source": source,
            "page": int(c.get("page") or 0),
        }
        for c in chunks
    ]
    col.upsert(ids=ids, documents=documents, metadatas=metadatas)
    return len(ids)


def retrieve(query: str, *, k: int = 5) -> list[RagHit]:
    query = (query or "").strip()
    if not query:
        return []

    col = _collection()
    total = col.count()
    if total == 0:
        return _empty_hits(query)

    n = min(k, total)
    result = col.query(query_texts=[query], n_results=n)
    docs = (result.get("documents") or [[]])[0]
    metas = (result.get("metadatas") or [[]])[0]
    dists = (result.get("distances") or [[]])[0]

    hits: list[RagHit] = []
    for i, text in enumerate(docs):
        if not text:
            continue
        meta = metas[i] if i < len(metas) else {}
        dist = dists[i] if i < len(dists) else None
        score = None if dist is None else round(max(0.0, 1.0 - float(dist)), 4)
        page_raw = meta.get("page")
        page = int(page_raw) if page_raw not in (None, "", 0, "0") else None
        hits.append(
            RagHit(
                text=str(text),
                source=str(meta.get("source", "unknown")),
                page=page,
                score=score,
            )
        )
    return hits


def _empty_hits(query: str) -> list[RagHit]:
    return [
        RagHit(
            text=(
                "Index RAG vide. Uploadez un PDF/MD ou lancez le seed samples/. "
                f"Requête: {query[:100]}"
            ),
            source="empty_index",
            page=None,
            score=0.0,
        )
    ]
