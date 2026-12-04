"""Drafter (owner: Emna). Writes ONLY from verified claims."""
from ..schemas.contract import Draft, Event, FactCheckResult


async def run(query: str, result: FactCheckResult, language: str) -> Draft:
    raise NotImplementedError("Agent Drafter réel non fourni (Emna)")


async def mock_run(query: str, result: FactCheckResult, language: str) -> Draft:
    events = [
        Event(date=c.event_date, title=c.statement.split(".")[0][:60], text=c.statement,
              theme=c.theme, reality=c.reality, sources=c.sources)
        for c in result.claims
    ]
    return Draft(title="Les grandes avancées en santé, 2006–2046",
                 summary="Des vaccins ARNm aux traitements personnalisés : un aperçu en phrases simples.",
                 events=events)
