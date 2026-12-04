"""Web Search agent — owned by Mave.

Stack: duckduckgo-search (free) + optional Tavily.
"""

from __future__ import annotations

try:
    from ddgs import DDGS  # modern package name
except ImportError:  # pragma: no cover
    from duckduckgo_search import DDGS

from app.config import get_settings
from app.schemas import DocumentJob, WebHit


async def run(job: DocumentJob, *, max_results: int = 5) -> list[WebHit]:
    query = _build_query(job)
    settings = get_settings()

    if settings.tavily_api_key:
        hits = await _tavily_search(query, settings.tavily_api_key, max_results)
        if hits:
            return hits

    hits = _ddg_search(query, max_results)
    if hits:
        return hits

    # Last resort: keep pipeline alive for demo / offline
    return [
        WebHit(
            title=f"Recherche limitée — {query[:70]}",
            url="https://duckduckgo.com/?q=" + query.replace(" ", "+")[:200],
            snippet=(
                "Aucun résultat web récupéré (réseau / rate-limit). "
                "Le Fact-Checker s'appuiera surtout sur le RAG."
            ),
        )
    ]


def _build_query(job: DocumentJob) -> str:
    base = (job.query or "").strip()
    if not base and job.source_text:
        base = job.source_text.strip().split("\n", 1)[0][:120]
    if job.analysis and job.analysis.entities:
        # Bias search toward historical entities
        extra = " ".join(job.analysis.entities[:5])
        if extra and extra.lower() not in base.lower():
            base = f"{base} {extra}".strip()
    return base or "événements historiques Europe 2006 2026"


def _ddg_search(query: str, max_results: int) -> list[WebHit]:
    try:
        with DDGS() as ddgs:
            rows = list(ddgs.text(query, max_results=max_results, region="wt-wt"))
    except TypeError:
        # Older duckduckgo-search signatures
        try:
            with DDGS() as ddgs:
                rows = list(ddgs.text(query, max_results=max_results))
        except Exception:
            return []
    except Exception:
        return []

    hits: list[WebHit] = []
    for r in rows or []:
        title = (r.get("title") or "Sans titre").strip()
        url = (r.get("href") or r.get("link") or r.get("url") or "").strip()
        snippet = (r.get("body") or r.get("snippet") or r.get("content") or "").strip()
        if not (title or snippet):
            continue
        hits.append(WebHit(title=title, url=url, snippet=snippet[:500]))
    return hits


async def _tavily_search(query: str, api_key: str, max_results: int) -> list[WebHit]:
    import httpx

    try:
        async with httpx.AsyncClient(timeout=30.0) as client:
            response = await client.post(
                "https://api.tavily.com/search",
                json={
                    "api_key": api_key,
                    "query": query,
                    "max_results": max_results,
                    "search_depth": "basic",
                },
            )
            if response.status_code != 200:
                return []
            data = response.json()
            return [
                WebHit(
                    title=(item.get("title") or "Sans titre").strip(),
                    url=(item.get("url") or "").strip(),
                    snippet=(item.get("content") or "")[:500],
                )
                for item in data.get("results", [])
            ]
    except Exception:
        return []
