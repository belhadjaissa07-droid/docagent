"""FROZEN JSON contract. Single source of truth shared by all agents, API and frontend."""
from typing import Literal
from pydantic import BaseModel, Field, model_validator

Theme = Literal["sante", "numerique", "environnement"]
Reality = Literal["REAL", "CANON_FICTION"]


class ProcessRequest(BaseModel):
    query: str = Field(min_length=3, max_length=500)
    document_text: str | None = None
    theme: Theme | None = None
    year_from: int = Field(2006, ge=2006, le=2046)
    year_to: int = Field(2046, ge=2006, le=2046)
    language: Literal["fr", "en"] = "fr"

    @model_validator(mode="after")
    def _years_ordered(self):
        if self.year_from > self.year_to:
            raise ValueError("year_from doit être <= year_to")
        return self


class Source(BaseModel):
    type: Literal["pdf", "web"]
    ref: str  # pdf filename or URL
    page: int | None = None
    snippet: str | None = None


class RagHit(BaseModel):
    text: str
    source: str
    page: int | None = None
    score: float
    reality: Reality
    theme: Theme | None = None
    year: int | None = None


class WebHit(BaseModel):
    title: str
    url: str
    snippet: str


class Claim(BaseModel):
    id: str
    event_date: str  # YYYY or YYYY-MM-DD
    statement: str
    confidence: Literal["high", "medium", "low"]
    reality: Reality
    theme: Theme | None = None
    sources: list[Source]


class Conflict(BaseModel):
    id: str
    message: str
    claim_ids: list[str]
    sources: list[Source]


class FactCheckResult(BaseModel):
    claims: list[Claim]
    conflicts: list[Conflict]
    warnings: list[str] = []


class Event(BaseModel):
    date: str
    title: str
    text: str
    theme: Theme | None = None
    reality: Reality
    sources: list[Source]


class Draft(BaseModel):
    title: str
    summary: str
    events: list[Event]


class FinalDoc(BaseModel):
    title: str
    summary: str
    events: list[Event]
    markdown: str


class AgentStatus(BaseModel):
    name: Literal["rag", "web_search", "fact_checker", "drafter", "reviewer"]
    status: Literal["ok", "failed", "skipped", "mock"]
    duration_ms: int = 0
    error: str | None = None


class ApiError(BaseModel):
    code: str  # VALIDATION_ERROR, NO_EVIDENCE, AGENT_FAILED, LLM_ERROR, INTERNAL
    message: str
    agent: str | None = None


class ProcessResponse(BaseModel):
    job_id: str
    status: Literal["ok", "partial", "error"]
    query: str
    rag_hits: list[RagHit] = []
    web_hits: list[WebHit] = []
    claims: list[Claim] = []
    conflicts: list[Conflict] = []
    warnings: list[str] = []
    draft: Draft | None = None
    final: FinalDoc | None = None
    agent_status: list[AgentStatus] = []
    error: ApiError | None = None
