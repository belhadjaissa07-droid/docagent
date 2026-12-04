"""Reviewer (owner: Emna). Simplifies wording, checks consistency, produces the final doc."""
from ..schemas.contract import Draft, FactCheckResult, FinalDoc
from ..utils import draft_to_markdown


async def run(draft: Draft, result: FactCheckResult, language: str) -> FinalDoc:
    raise NotImplementedError("Agent Reviewer réel non fourni (Emna)")


async def mock_run(draft: Draft, result: FactCheckResult, language: str) -> FinalDoc:
    return FinalDoc(title=draft.title, summary=draft.summary, events=draft.events,
                    markdown=draft_to_markdown(draft))
