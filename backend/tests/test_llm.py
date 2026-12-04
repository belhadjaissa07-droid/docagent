import asyncio
import httpx
import pytest
from pydantic import BaseModel
from app import llm


class Out(BaseModel):
    answer: str


def _ok(content):
    return httpx.Response(200, json={"choices": [{"message": {"content": content}}]})


@pytest.fixture(autouse=True)
def setup(monkeypatch):
    monkeypatch.setenv("GROQ_API_KEY", "test-key")
    monkeypatch.setattr(llm, "BACKOFF_S", 0)
    yield
    llm._transport = None


def _use(handler):
    llm._transport = httpx.MockTransport(handler)


def test_retry_on_429_then_success():
    calls = {"n": 0}

    def handler(req):
        calls["n"] += 1
        return httpx.Response(429) if calls["n"] == 1 else _ok("bonjour")

    _use(handler)
    assert asyncio.run(llm.chat([{"role": "user", "content": "hi"}])) == "bonjour"
    assert calls["n"] == 2


def test_gives_up_after_retries():
    _use(lambda req: httpx.Response(503))
    with pytest.raises(llm.LLMError):
        asyncio.run(llm.chat([{"role": "user", "content": "hi"}]))


def test_invalid_json_then_valid():
    seq = iter(["pas du json", '```json\n{"answer": "ok"}\n```'])
    _use(lambda req: _ok(next(seq)))
    out = asyncio.run(llm.chat([{"role": "user", "content": "x"}], schema=Out))
    assert out.answer == "ok"


def test_invalid_json_twice_raises():
    _use(lambda req: _ok("nope"))
    with pytest.raises(llm.LLMError):
        asyncio.run(llm.chat([{"role": "user", "content": "x"}], schema=Out))


def test_missing_key(monkeypatch):
    monkeypatch.setenv("GROQ_API_KEY", "")
    with pytest.raises(llm.LLMError):
        asyncio.run(llm.chat([{"role": "user", "content": "x"}]))
