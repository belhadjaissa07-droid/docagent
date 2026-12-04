"""Orchestrator — owned by Wejden. Routes intents and runs the multi-agent pipeline."""

from __future__ import annotations

from app.agents import analyze, drafter, factcheck, rag_agent, reviewer, search
from app.schemas import DocumentJob, DocumentJobRequest, Draft, EventItem, UserIntent


async def run_pipeline(request: DocumentJobRequest) -> DocumentJob:
    job = DocumentJob(
        query=request.query,
        source_text=request.source_text,
        user_intent=request.user_intent,
    )

    intent = request.user_intent

    # Targeted edit paths (challenge: corrections / reformulations ciblées)
    if intent in {UserIntent.correct, UserIntent.reformulate, UserIntent.simplify}:
        job.draft = _draft_from_source(job)
        job.final, job.edits = await reviewer.run(job)
        job.meta = {"pipeline": intent.value, "agents": ["reviewer"]}
        if request.accepted_edit_ids and job.final:
            job.final.accepted_edit_ids = request.accepted_edit_ids
        return job

    if intent == UserIntent.verify:
        job.analysis = await analyze.run(job)
        job.rag_hits = await rag_agent.run(job)
        job.web_hits = await search.run(job)
        job.claims, job.conflicts, job.missing = await factcheck.run(job)
        job.meta = {
            "pipeline": "verify",
            "agents": ["analyze", "rag", "search", "factcheck"],
        }
        return job

    # full_pipeline | summarize
    job.analysis = await analyze.run(job)
    job.rag_hits = await rag_agent.run(job)
    job.web_hits = await search.run(job)
    job.claims, job.conflicts, job.missing = await factcheck.run(job)
    job.draft = await drafter.run(job)
    job.final, job.edits = await reviewer.run(job)
    job.meta = {
        "pipeline": intent.value,
        "agents": ["analyze", "rag", "search", "factcheck", "drafter", "reviewer"],
    }

    if request.accepted_edit_ids and job.final:
        job.final.accepted_edit_ids = request.accepted_edit_ids

    return job


def _draft_from_source(job: DocumentJob) -> Draft:
    """Build a minimal draft so the Reviewer can diff source text."""
    text = (job.source_text or job.query or "").strip()
    title = job.query or "Correction rédactionnelle"
    if not text:
        return Draft(title=title, summary="", events=[])
    return Draft(
        title=title,
        summary=text[:500],
        events=[
            EventItem(
                date=None,
                title="Passage à restaurer",
                text=text[:800],
                sources=["source_text"],
            )
        ],
    )
