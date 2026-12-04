"""Shared contracts — Lead freezes; everyone imports from here."""

from __future__ import annotations

from enum import Enum
from typing import Any
from uuid import uuid4

from pydantic import BaseModel, Field


class UserIntent(str, Enum):
    full_pipeline = "full_pipeline"
    correct = "correct"
    reformulate = "reformulate"
    simplify = "simplify"
    verify = "verify"
    summarize = "summarize"


class Analysis(BaseModel):
    language: str = "fr"
    outline: list[str] = Field(default_factory=list)
    entities: list[str] = Field(default_factory=list)


class RagHit(BaseModel):
    text: str
    source: str
    page: int | None = None
    score: float | None = None


class WebHit(BaseModel):
    title: str
    url: str
    snippet: str


class Claim(BaseModel):
    id: str
    event_date: str | None = None
    statement: str
    confidence: str = "medium"  # high | medium | low
    sources: list[str] = Field(default_factory=list)


class Conflict(BaseModel):
    id: str
    type: str = "contradiction"
    message: str
    sources: list[str] = Field(default_factory=list)


class MissingInfo(BaseModel):
    id: str
    message: str


class EventItem(BaseModel):
    date: str | None = None
    title: str
    text: str
    sources: list[str] = Field(default_factory=list)


class Draft(BaseModel):
    title: str = ""
    summary: str = ""
    events: list[EventItem] = Field(default_factory=list)


class EditOp(BaseModel):
    id: str
    type: str = "replace"
    before: str
    after: str
    rationale: str = ""


class FinalDoc(BaseModel):
    title: str = ""
    summary: str = ""
    events: list[EventItem] = Field(default_factory=list)
    markdown: str = ""
    accepted_edit_ids: list[str] = Field(default_factory=list)


class DocumentJobRequest(BaseModel):
    query: str = ""
    source_text: str = ""
    user_intent: UserIntent = UserIntent.full_pipeline
    accepted_edit_ids: list[str] = Field(default_factory=list)


class DocumentJob(BaseModel):
    job_id: str = Field(default_factory=lambda: str(uuid4()))
    query: str = ""
    source_text: str = ""
    user_intent: UserIntent = UserIntent.full_pipeline
    analysis: Analysis | None = None
    rag_hits: list[RagHit] = Field(default_factory=list)
    web_hits: list[WebHit] = Field(default_factory=list)
    claims: list[Claim] = Field(default_factory=list)
    conflicts: list[Conflict] = Field(default_factory=list)
    missing: list[MissingInfo] = Field(default_factory=list)
    draft: Draft | None = None
    edits: list[EditOp] = Field(default_factory=list)
    final: FinalDoc | None = None
    meta: dict[str, Any] = Field(default_factory=dict)


class ProcessResponse(BaseModel):
    job: DocumentJob
