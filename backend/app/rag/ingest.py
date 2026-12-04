"""PDF / text ingestion — owned by Eya Rhaiem.

Stack: PyMuPDF (fitz) + LangChain text splitters + Chroma upsert.
"""

from __future__ import annotations

from pathlib import Path

import pymupdf
from langchain_text_splitters import RecursiveCharacterTextSplitter

from app.rag.store import upsert_chunks


def extract_text_from_pdf(path: str | Path) -> list[tuple[int, str]]:
    """Return list of (page_number_1based, text)."""
    doc = pymupdf.open(str(path))
    pages: list[tuple[int, str]] = []
    try:
        for i, page in enumerate(doc):
            text = page.get_text("text") or ""
            if text.strip():
                pages.append((i + 1, text))
    finally:
        doc.close()
    return pages


def extract_text_from_file(path: str | Path) -> list[tuple[int | None, str]]:
    path = Path(path)
    if path.suffix.lower() == ".pdf":
        return [(p, t) for p, t in extract_text_from_pdf(path)]
    text = path.read_text(encoding="utf-8", errors="ignore")
    return [(1, text)] if text.strip() else []


def chunk_pages(
    pages: list[tuple[int | None, str]],
    *,
    chunk_size: int = 800,
    chunk_overlap: int = 120,
) -> list[dict]:
    splitter = RecursiveCharacterTextSplitter(
        chunk_size=chunk_size,
        chunk_overlap=chunk_overlap,
        separators=["\n\n", "\n", ". ", " ", ""],
    )
    chunks: list[dict] = []
    for page, text in pages:
        for piece in splitter.split_text(text):
            clean = piece.strip()
            if clean:
                chunks.append({"text": clean, "page": page})
    return chunks


def ingest_file(path: str | Path) -> dict:
    """Extract → chunk → upsert into vector store. Returns metadata for API."""
    path = Path(path)
    pages = extract_text_from_file(path)
    full_text = "\n".join(t for _, t in pages)
    chunks = chunk_pages(pages)
    upsert_chunks(source=path.name, chunks=chunks)
    return {
        "source": path.name,
        "chars": len(full_text),
        "chunks": len(chunks),
        "preview": full_text[:500],
        "text": full_text,
    }


def ingest_text(text: str, *, source: str = "pasted_text.txt") -> dict:
    """Index pasted / raw text (challenge: soumettre du texte)."""
    text = (text or "").strip()
    if not text:
        return {"source": source, "chars": 0, "chunks": 0, "preview": "", "text": ""}
    pages: list[tuple[int | None, str]] = [(1, text)]
    chunks = chunk_pages(pages)
    upsert_chunks(source=source, chunks=chunks)
    return {
        "source": source,
        "chars": len(text),
        "chunks": len(chunks),
        "preview": text[:500],
        "text": text,
    }


def ingest_directory(folder: str | Path, *, patterns: tuple[str, ...] = ("*.md", "*.txt", "*.pdf")) -> dict:
    """Seed / bulk ingest for demo corpus."""
    folder = Path(folder)
    if not folder.exists():
        return {"folder": str(folder), "files": 0, "chunks": 0}

    files_done = 0
    chunks_total = 0
    for pattern in patterns:
        for path in sorted(folder.glob(pattern)):
            if not path.is_file():
                continue
            meta = ingest_file(path)
            files_done += 1
            chunks_total += int(meta["chunks"])
    return {"folder": str(folder), "files": files_done, "chunks": chunks_total}
