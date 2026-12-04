from app.agents import rag, fact_checker
from tests.conftest import boom

BODY = {"query": "Les grandes avancées en santé de 2006 à 2046"}


def test_happy_path(client):
    r = client.post("/api/process", json=BODY)
    assert r.status_code == 200
    d = r.json()
    assert d["status"] == "ok"
    assert [s["name"] for s in d["agent_status"]] == ["rag", "web_search", "fact_checker", "drafter", "reviewer"]
    assert {c["reality"] for c in d["claims"]} == {"REAL", "CANON_FICTION"}
    assert d["conflicts"] and d["final"]["markdown"]


def test_rag_failure_is_partial(client, monkeypatch):
    monkeypatch.setattr(rag, "mock_run", boom)
    d = client.post("/api/process", json=BODY).json()
    assert d["status"] == "partial"
    assert d["warnings"]
    assert next(s for s in d["agent_status"] if s["name"] == "rag")["status"] == "failed"


def test_factcheck_failure_stops_pipeline(client, monkeypatch):
    monkeypatch.setattr(fact_checker, "mock_run", boom)
    d = client.post("/api/process", json=BODY).json()
    assert d["status"] == "error"
    assert d["error"]["code"] == "AGENT_FAILED" and d["error"]["agent"] == "fact_checker"
    st = {s["name"]: s["status"] for s in d["agent_status"]}
    assert st["drafter"] == "skipped" and st["reviewer"] == "skipped"
    assert d["final"] is None and d["draft"] is None


def test_future_only_skips_web(client):
    d = client.post("/api/process", json={**BODY, "year_from": 2030}).json()
    st = {s["name"]: s["status"] for s in d["agent_status"]}
    assert st["web_search"] == "skipped"


def test_invalid_requests(client):
    r = client.post("/api/process", json={"query": "ab"})
    assert r.status_code == 422 and r.json()["error"]["code"] == "VALIDATION_ERROR"
    r = client.post("/api/process", json={**BODY, "year_from": 2040, "year_to": 2010})
    assert r.status_code == 422 and r.json()["status"] == "error"
