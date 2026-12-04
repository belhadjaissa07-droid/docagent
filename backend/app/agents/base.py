"""Agent registry: resolves real or mock implementation per agent from env flags."""
import importlib
from typing import Callable
from ..config import get_settings

_FLAGS = {
    "rag": "use_mock_rag",
    "web_search": "use_mock_web",
    "fact_checker": "use_mock_factcheck",
    "drafter": "use_mock_drafter",
    "reviewer": "use_mock_reviewer",
}


def get_agent(name: str) -> tuple[Callable, bool]:
    """Returns (async callable, is_mock). Resolved at call time (monkeypatch-friendly)."""
    module = importlib.import_module(f".{name}", package=__package__)
    use_mock = getattr(get_settings(), _FLAGS[name])
    return (module.mock_run if use_mock else module.run), use_mock
