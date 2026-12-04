"""RAG agent (owner: Eya). Real implementation to be provided; mock for orchestration tests."""
from ..schemas.contract import RagHit, Theme


async def run(query: str, document_text: str | None, theme: Theme | None,
              year_from: int, year_to: int) -> list[RagHit]:
    raise NotImplementedError("Agent RAG réel non fourni (Eya)")


async def mock_run(query: str, document_text: str | None, theme: Theme | None,
                   year_from: int, year_to: int) -> list[RagHit]:
    return [
        RagHit(text="Le 11 décembre 2020, la première campagne de vaccination ARNm débute.",
               source="sante_2006_2026.pdf", page=4, score=0.88, reality="REAL", theme="sante", year=2020),
        RagHit(text="En 2031, le premier traitement personnalisé par IA contre un cancer rare est approuvé.",
               source="sante_futur_2027_2046.pdf", page=2, score=0.84, reality="CANON_FICTION", theme="sante", year=2031),
    ]
