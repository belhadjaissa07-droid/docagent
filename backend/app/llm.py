"""LLM client — owned by Wejden (with Lead). Agents only call `chat()` / `chat_json()`."""

from __future__ import annotations

import json
from typing import Any

from groq import AsyncGroq
from tenacity import retry, stop_after_attempt, wait_exponential

from app.agents.base import extract_json
from app.config import get_settings


@retry(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=1, min=1, max=8))
async def chat(
    messages: list[dict[str, str]],
    *,
    temperature: float = 0.2,
    response_format: dict[str, str] | None = None,
) -> str:
    """Chat with Groq (default) or Mistral-compatible OpenAI API."""
    settings = get_settings()
    provider = settings.llm_provider.lower()

    if provider == "groq":
        if not settings.groq_api_key:
            return _stub_response()
        client = AsyncGroq(api_key=settings.groq_api_key)
        kwargs: dict[str, Any] = {
            "model": settings.groq_model,
            "messages": messages,
            "temperature": temperature,
        }
        if response_format:
            kwargs["response_format"] = response_format
        completion = await client.chat.completions.create(**kwargs)
        return completion.choices[0].message.content or ""

    if provider == "mistral":
        return await _mistral_chat(messages, temperature=temperature)

    raise ValueError(f"Unsupported LLM_PROVIDER: {provider}")


async def chat_json(
    messages: list[dict[str, str]],
    *,
    temperature: float = 0.1,
) -> Any:
    """Ask the model for JSON and parse it."""
    enriched = list(messages)
    if enriched and enriched[0]["role"] == "system":
        enriched[0] = {
            **enriched[0],
            "content": enriched[0]["content"] + "\nRespond with valid JSON only.",
        }
    else:
        enriched.insert(0, {"role": "system", "content": "Respond with valid JSON only."})

    raw = await chat(
        enriched,
        temperature=temperature,
        response_format={"type": "json_object"},
    )
    try:
        return extract_json(raw)
    except Exception:
        return {"raw": raw}


async def _mistral_chat(messages: list[dict[str, str]], *, temperature: float) -> str:
    import httpx

    settings = get_settings()
    if not settings.mistral_api_key:
        return _stub_response()

    payload = {
        "model": settings.mistral_model,
        "messages": messages,
        "temperature": temperature,
        "response_format": {"type": "json_object"},
    }
    headers = {
        "Authorization": f"Bearer {settings.mistral_api_key}",
        "Content-Type": "application/json",
    }
    async with httpx.AsyncClient(timeout=90.0) as client:
        response = await client.post(
            "https://api.mistral.ai/v1/chat/completions",
            json=payload,
            headers=headers,
        )
        response.raise_for_status()
        return response.json()["choices"][0]["message"]["content"]


def _stub_response() -> str:
    return json.dumps(
        {
            "stub": True,
            "message": "Set GROQ_API_KEY (or MISTRAL_API_KEY) in .env to enable the LLM.",
        }
    )
