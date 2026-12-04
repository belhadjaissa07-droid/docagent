"""FastAPI entrypoint — Lead owns this.

Stack: FastAPI + Pydantic v2 + OrjsonResponse + modern CORS.
"""

from pathlib import Path

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import ORJSONResponse

from app.api.routes import router
from app.config import get_settings
from app.rag.bootstrap import seed_samples_if_empty

settings = get_settings()
Path(settings.upload_dir).mkdir(parents=True, exist_ok=True)
Path(settings.rag_data_dir).mkdir(parents=True, exist_ok=True)

app = FastAPI(
    title="DocAgent API",
    description="Multi-agent document assistant — Nuit de l'Info (IA / LLM / RAG / Agentic AI)",
    version="0.1.0",
    default_response_class=ORJSONResponse,
)


@app.on_event("startup")
def _startup_seed() -> None:
    """Eya: auto-load samples/ into Chroma when empty."""
    try:
        info = seed_samples_if_empty()
        app.state.rag_seed = info
    except Exception as exc:  # noqa: BLE001 — never block API boot
        app.state.rag_seed = {"seeded": False, "error": str(exc)}

origins = [o.strip() for o in settings.cors_origins.split(",") if o.strip()]
app.add_middleware(
    CORSMiddleware,
    allow_origins=origins or ["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(router, prefix="/api")


@app.get("/")
async def root() -> dict:
    return {
        "name": "DocAgent",
        "stack": {
            "api": "FastAPI + Pydantic v2 + orjson",
            "llm": "Groq Async SDK (Mistral optional)",
            "rag": "PyMuPDF + LangChain splitters + Chroma",
            "search": "DuckDuckGo (free) / Tavily optional",
            "agents": "Analyze, RAG, Search, FactCheck, Drafter, Reviewer",
        },
        "docs": "/docs",
        "health": "/api/health",
        "process": "POST /api/process",
        "upload": "POST /api/upload",
    }
