"""Web search agent (owner: Mave). Only called for the REAL period (<= 2026)."""
from ..schemas.contract import WebHit


async def run(query: str, year_from: int, year_to: int) -> list[WebHit]:
    raise NotImplementedError("Agent Web Search réel non fourni (Mave)")


async def mock_run(query: str, year_from: int, year_to: int) -> list[WebHit]:
    return [
        WebHit(title="Premières vaccinations ARNm", url="https://example.org/vaccination-2020",
               snippet="Les premières vaccinations hors essais cliniques ont lieu le 8 décembre 2020."),
    ]
