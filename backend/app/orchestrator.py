"""Orchestrator: RAG + Web (parallel) -> FactChecker -> Drafter -> Reviewer."""
import asyncio
import logging
import time
from uuid import uuid4
from pydantic import TypeAdapter, ValidationError

from .agents.base import get_agent
from .config import get_settings
from .schemas.contract import (
    AgentStatus, ApiError, Draft, FactCheckResult, FinalDoc, ProcessRequest,
    ProcessResponse, RagHit, WebHit,
)
from .utils import draft_to_markdown

log = logging.getLogger("docagent.orchestrator")

LAST_REAL_YEAR = 2026  # after this, events are CANON_FICTION: web search never used

_A_RAG = TypeAdapter(list[RagHit])
_A_WEB = TypeAdapter(list[WebHit])
_A_FC = TypeAdapter(FactCheckResult)
_A_DRAFT = TypeAdapter(Draft)
_A_FINAL = TypeAdapter(FinalDoc)


def make_error(code: str, message: str, agent: str | None = None, query: str = "",
               job_id: str | None = None, agent_status: list[AgentStatus] | None = None,
               **extra) -> ProcessResponse:
    return ProcessResponse(job_id=job_id or str(uuid4()), status="error", query=query,
                           agent_status=agent_status or [],
                           error=ApiError(code=code, message=message, agent=agent), **extra)


async def _run_agent(name: str, adapter: TypeAdapter, *args):
    """Never raises: returns (validated_result | None, AgentStatus)."""
    fn, is_mock = get_agent(name)
    t0 = time.perf_counter()
    result, error = None, None
    try:
        raw = await asyncio.wait_for(fn(*args), timeout=get_settings().agent_timeout_s)
        result = adapter.validate_python(raw)  # invalid output == failure
    except asyncio.TimeoutError:
        error = "Timeout"
    except ValidationError as e:
        error = f"Sortie invalide : {str(e)[:200]}"
    except Exception as e:  # agent bug / not implemented / LLM error
        error = f"{type(e).__name__}: {e}"
    ms = int((time.perf_counter() - t0) * 1000)
    status = "failed" if error else ("mock" if is_mock else "ok")
    return result, AgentStatus(name=name, status=status, duration_ms=ms, error=error)


def _skipped(name: str) -> AgentStatus:
    return AgentStatus(name=name, status="skipped")


async def process(req: ProcessRequest) -> ProcessResponse:
    job_id = str(uuid4())
    log.info("job=%s start query=%r", job_id, req.query)
    statuses: list[AgentStatus] = []
    warnings: list[str] = []
    degraded = False

    # 1. RAG + Web in parallel (web only for the real period)
    web_applicable = req.year_from <= LAST_REAL_YEAR
    jobs = [_run_agent("rag", _A_RAG, req.query, req.document_text, req.theme,
                       req.year_from, req.year_to)]
    if web_applicable:
        jobs.append(_run_agent("web_search", _A_WEB, req.query, req.year_from,
                               min(req.year_to, LAST_REAL_YEAR)))
    outs = await asyncio.gather(*jobs)

    rag_hits, st = outs[0]
    statuses.append(st)
    if st.status == "failed":
        degraded = True
        warnings.append("Recherche dans les PDF indisponible : résultats basés sur le web uniquement.")

    web_hits: list[WebHit] = []
    if web_applicable:
        web_hits, st = outs[1]
        statuses.append(st)
        if st.status == "failed":
            degraded = True
            warnings.append("Recherche web indisponible : résultats basés sur les PDF uniquement.")
    else:
        statuses.append(_skipped("web_search"))
    rag_hits, web_hits = rag_hits or [], web_hits or []

    def fail(code, msg, agent=None):
        rest = {s.name for s in statuses}
        for n in ("fact_checker", "drafter", "reviewer"):
            if n not in rest:
                statuses.append(_skipped(n))
        return make_error(code, msg, agent, req.query, job_id, statuses,
                          rag_hits=rag_hits, web_hits=web_hits, warnings=warnings)

    if not rag_hits and not web_hits:
        return fail("NO_EVIDENCE", "Aucune source trouvée pour cette question.")

    # 2. Fact-check (hard dependency: never draft unverified claims)
    fc, st = await _run_agent("fact_checker", _A_FC, req.query, rag_hits, web_hits)
    statuses.append(st)
    if fc is None:
        return fail("AGENT_FAILED", "La vérification des faits a échoué : rédaction annulée.", "fact_checker")
    for w in fc.warnings:
        if w not in warnings:
            warnings.append(w)

    def response(status, draft=None, final=None):
        return ProcessResponse(job_id=job_id, status=status, query=req.query, rag_hits=rag_hits,
                               web_hits=web_hits, claims=fc.claims, conflicts=fc.conflicts,
                               warnings=warnings, draft=draft, final=final, agent_status=statuses)

    # 3. Draft
    draft, st = await _run_agent("drafter", _A_DRAFT, req.query, fc, req.language)
    statuses.append(st)
    if draft is None:
        statuses.append(_skipped("reviewer"))
        warnings.append("Rédaction indisponible : seules les données vérifiées sont fournies.")
        return response("partial")

    # 4. Review (fallback: markdown built from the draft)
    final, st = await _run_agent("reviewer", _A_FINAL, draft, fc, req.language)
    statuses.append(st)
    if final is None:
        degraded = True
        warnings.append("Relecture indisponible : version brouillon affichée.")
        final = FinalDoc(title=draft.title, summary=draft.summary, events=draft.events,
                         markdown=draft_to_markdown(draft))

    log.info("job=%s done degraded=%s", job_id, degraded)
    return response("partial" if degraded else "ok", draft, final)
