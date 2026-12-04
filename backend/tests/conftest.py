import pytest
from fastapi.testclient import TestClient


@pytest.fixture(autouse=True)
def all_mocks(monkeypatch):
    for k in ("RAG", "WEB", "FACTCHECK", "DRAFTER", "REVIEWER"):
        monkeypatch.setenv(f"USE_MOCK_{k}", "true")


@pytest.fixture
def client():
    from app.main import app
    return TestClient(app)


async def boom(*a, **k):
    raise RuntimeError("boom")
