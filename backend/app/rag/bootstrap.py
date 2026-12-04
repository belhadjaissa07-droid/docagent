"""Seed demo corpus on startup — owned by Eya."""

from __future__ import annotations

from pathlib import Path

from app.rag.ingest import ingest_directory
from app.rag.store import collection_count


def seed_samples_if_empty() -> dict:
    """Load samples/ into Chroma when the index is empty."""
    count_before = collection_count()
    if count_before > 0:
        return {"seeded": False, "reason": "index_not_empty", "count": count_before}

    candidates = [
        Path(__file__).resolve().parents[3] / "samples",  # docagent/samples
        Path.cwd() / "samples",
        Path.cwd().parent / "samples",
    ]
    folder = next((p for p in candidates if p.exists()), None)
    if folder is None:
        return {"seeded": False, "reason": "samples_not_found", "count": 0}

    result = ingest_directory(folder)
    return {
        "seeded": True,
        "folder": str(folder),
        "files": result["files"],
        "chunks": result["chunks"],
        "count": collection_count(),
    }
