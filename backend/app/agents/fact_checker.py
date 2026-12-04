"""Fact-Checker (owner: Mave).
REAL claims: compare PDF vs web, flag conflicts.
CANON_FICTION claims: internal consistency only, NEVER verified/debunked via web."""
from ..schemas.contract import FactCheckResult, Claim, Conflict, Source, RagHit, WebHit


async def run(query: str, rag_hits: list[RagHit], web_hits: list[WebHit]) -> FactCheckResult:
    raise NotImplementedError("Agent Fact-Checker réel non fourni (Mave)")


async def mock_run(query: str, rag_hits: list[RagHit], web_hits: list[WebHit]) -> FactCheckResult:
    pdf_real = Source(type="pdf", ref="sante_2006_2026.pdf", page=4)
    web = Source(type="web", ref="https://example.org/vaccination-2020")
    pdf_fiction = Source(type="pdf", ref="sante_futur_2027_2046.pdf", page=2)
    return FactCheckResult(
        claims=[
            Claim(id="c1", event_date="2020-12-08",
                  statement="Les premières vaccinations ARNm hors essais cliniques ont lieu en décembre 2020.",
                  confidence="medium", reality="REAL", theme="sante", sources=[pdf_real, web]),
            Claim(id="c2", event_date="2031-06-12",
                  statement="Un premier traitement personnalisé par IA contre un cancer rare est approuvé.",
                  confidence="high", reality="CANON_FICTION", theme="sante", sources=[pdf_fiction]),
        ],
        conflicts=[
            Conflict(id="x1", claim_ids=["c1"],
                     message="La date diffère : le PDF indique le 11 décembre 2020, le site web le 8 décembre 2020.",
                     sources=[pdf_real, web]),
        ],
        warnings=["Les événements après 2026 sont imaginés : ils ne peuvent pas être vérifiés sur le web."],
    )
