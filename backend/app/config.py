"""Settings read from environment (.env). Read at call time so tests can monkeypatch."""
import os
from dataclasses import dataclass
from dotenv import load_dotenv

load_dotenv()


def _flag(name: str, default: str = "true") -> bool:
    return os.getenv(name, default).strip().lower() in ("1", "true", "yes", "on")


@dataclass(frozen=True)
class Settings:
    groq_api_key: str
    groq_model: str
    llm_timeout_s: float
    agent_timeout_s: float
    use_mock_rag: bool
    use_mock_web: bool
    use_mock_factcheck: bool
    use_mock_drafter: bool
    use_mock_reviewer: bool


def get_settings() -> Settings:
    return Settings(
        groq_api_key=os.getenv("GROQ_API_KEY", ""),
        groq_model=os.getenv("GROQ_MODEL", "llama-3.3-70b-versatile"),
        llm_timeout_s=float(os.getenv("LLM_TIMEOUT_S", "30")),
        agent_timeout_s=float(os.getenv("AGENT_TIMEOUT_S", "60")),
        use_mock_rag=_flag("USE_MOCK_RAG"),
        use_mock_web=_flag("USE_MOCK_WEB"),
        use_mock_factcheck=_flag("USE_MOCK_FACTCHECK"),
        use_mock_drafter=_flag("USE_MOCK_DRAFTER"),
        use_mock_reviewer=_flag("USE_MOCK_REVIEWER"),
    )
