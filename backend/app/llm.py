"""Reusable LLM service. All provider details (Groq) live in this file only."""
import asyncio
import json
import re
import httpx
from pydantic import BaseModel, ValidationError
from .config import get_settings

GROQ_URL = "https://api.groq.com/openai/v1/chat/completions"
BACKOFF_S = 0.5          # base backoff, tests set it to 0
_transport = None         # tests inject httpx.MockTransport here


class LLMError(Exception):
    def __init__(self, code: str, message: str):
        super().__init__(message)
        self.code = code
        self.message = message


def _strip_fences(text: str) -> str:
    text = text.strip()
    m = re.match(r"^```(?:json)?\s*(.*?)\s*```$", text, re.S)
    return m.group(1) if m else text


async def _call(messages: list[dict], json_mode: bool, temperature: float, max_tokens: int) -> str:
    s = get_settings()
    if not s.groq_api_key:
        raise LLMError("LLM_ERROR", "GROQ_API_KEY manquante (.env)")
    payload = {
        "model": s.groq_model,
        "messages": messages,
        "temperature": temperature,
        "max_tokens": max_tokens,
    }
    if json_mode:
        payload["response_format"] = {"type": "json_object"}
    headers = {"Authorization": f"Bearer {s.groq_api_key}"}  # never logged

    last = "inconnue"
    for attempt in range(3):  # 1 try + 2 retries
        try:
            async with httpx.AsyncClient(timeout=s.llm_timeout_s, transport=_transport) as client:
                r = await client.post(GROQ_URL, json=payload, headers=headers)
            if r.status_code in (429, 500, 502, 503, 504):
                last = f"HTTP {r.status_code}"
            elif r.status_code >= 400:
                raise LLMError("LLM_ERROR", f"Erreur du fournisseur LLM (HTTP {r.status_code})")
            else:
                try:
                    return r.json()["choices"][0]["message"]["content"]
                except (KeyError, IndexError, ValueError):
                    raise LLMError("LLM_ERROR", "Réponse LLM mal formée")
        except (httpx.TimeoutException, httpx.TransportError) as e:
            last = type(e).__name__
        if attempt < 2:
            await asyncio.sleep(BACKOFF_S * (2 ** attempt))
    raise LLMError("LLM_ERROR", f"LLM indisponible après 3 tentatives ({last})")


async def chat(
    messages: list[dict],
    *,
    schema: type[BaseModel] | None = None,
    json_mode: bool = False,
    temperature: float = 0.2,
    max_tokens: int = 2048,
) -> str | BaseModel:
    """Plain text if no schema; otherwise a validated Pydantic instance (1 corrective retry)."""
    if schema is None:
        return await _call(messages, json_mode, temperature, max_tokens)

    system = {
        "role": "system",
        "content": "Réponds uniquement avec du JSON valide conforme à ce schéma : "
        + json.dumps(schema.model_json_schema(), ensure_ascii=False),
    }
    msgs = [system] + list(messages)
    for attempt in range(2):
        raw = await _call(msgs, True, temperature, max_tokens)
        try:
            return schema.model_validate_json(_strip_fences(raw))
        except ValidationError as e:
            if attempt == 1:
                raise LLMError("LLM_ERROR", f"Sortie LLM invalide : {str(e)[:200]}")
            msgs = msgs + [
                {"role": "assistant", "content": raw},
                {"role": "user", "content": f"Réponse invalide ({str(e)[:300]}). Renvoie uniquement le JSON corrigé."},
            ]
    raise LLMError("LLM_ERROR", "Sortie LLM invalide")  # unreachable
