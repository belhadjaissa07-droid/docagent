"""App settings — Wejden / Lead."""

from __future__ import annotations

from functools import lru_cache
from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict

ROOT = Path(__file__).resolve().parents[2]  # backend/
PROJECT = ROOT.parent  # docagent/


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=(str(PROJECT / ".env"), str(ROOT / ".env"), ".env"),
        env_file_encoding="utf-8",
        extra="ignore",
    )

    llm_provider: str = "groq"
    groq_api_key: str = ""
    groq_model: str = "llama-3.3-70b-versatile"
    mistral_api_key: str = ""
    mistral_model: str = "mistral-small-latest"

    tavily_api_key: str = ""
    serper_api_key: str = ""

    backend_host: str = "0.0.0.0"
    backend_port: int = 8000
    cors_origins: str = "http://localhost:5173,http://127.0.0.1:5173"

    rag_data_dir: str = str(ROOT / "data" / "chroma")
    upload_dir: str = str(ROOT / "data" / "uploads")


@lru_cache
def get_settings() -> Settings:
    return Settings()
