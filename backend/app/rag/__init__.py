"""RAG package — owned by Eya Rhaiem."""

from app.rag.ingest import ingest_directory, ingest_file, ingest_text
from app.rag.store import collection_count, retrieve, upsert_chunks

__all__ = [
    "collection_count",
    "ingest_directory",
    "ingest_file",
    "ingest_text",
    "retrieve",
    "upsert_chunks",
]
