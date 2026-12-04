"""REST API — Wejden owns glue; Eya owns /upload + /rag/*."""

from __future__ import annotations

from pathlib import Path

from fastapi import APIRouter, File, HTTPException, UploadFile
from pydantic import BaseModel, Field

from app.agents.orchestrator import run_pipeline
from app.config import get_settings
from app.rag.bootstrap import seed_samples_if_empty
from app.rag.ingest import ingest_file, ingest_text
from app.rag.store import collection_count
from app.schemas import DocumentJobRequest, ProcessResponse

router = APIRouter()


class IndexTextRequest(BaseModel):
    text: str = Field(min_length=1)
    source: str = "pasted_text.txt"


@router.get("/health")
async def health() -> dict:
    return {
        "status": "ok",
        "service": "docagent",
        "rag_chunks": collection_count(),
        "python_stack": "3.12+/fastapi/chromadb/groq",
    }


@router.post("/process", response_model=ProcessResponse)
async def process(request: DocumentJobRequest) -> ProcessResponse:
    """Main integration endpoint for the UI and (later) the national app."""
    if not request.query and not request.source_text:
        raise HTTPException(status_code=400, detail="Provide query and/or source_text")
    job = await run_pipeline(request)
    return ProcessResponse(job=job)


@router.post("/upload")
async def upload(file: UploadFile = File(...)) -> dict:
    """Upload TXT/MD/PDF → extract → chunk → Chroma index (Eya)."""
    settings = get_settings()
    upload_dir = Path(settings.upload_dir)
    upload_dir.mkdir(parents=True, exist_ok=True)

    suffix = Path(file.filename or "upload.txt").suffix.lower()
    if suffix not in {".txt", ".md", ".pdf"}:
        raise HTTPException(status_code=400, detail="Only .txt, .md, .pdf allowed")

    dest = upload_dir / (file.filename or f"upload{suffix}")
    content = await file.read()
    dest.write_bytes(content)

    meta = ingest_file(dest)
    return {
        "filename": meta["source"],
        "chars": meta["chars"],
        "chunks": meta["chunks"],
        "preview": meta["preview"],
        "rag_chunks_total": collection_count(),
    }


@router.post("/rag/index-text")
async def rag_index_text(body: IndexTextRequest) -> dict:
    """Index pasted text into RAG (Eya)."""
    meta = ingest_text(body.text, source=body.source)
    return {**meta, "rag_chunks_total": collection_count()}


@router.get("/rag/status")
async def rag_status() -> dict:
    return {"rag_chunks": collection_count()}


@router.post("/rag/seed")
async def rag_seed() -> dict:
    """Force-attempt sample corpus seed (no-op if index already filled)."""
    return seed_samples_if_empty()
