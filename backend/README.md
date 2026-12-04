# DocAgent backend

## Modern Python stack

| Layer | Tech |
|-------|------|
| Runtime | **Python 3.12+** |
| Package mgmt | **uv** (recommended) or pip |
| API | **FastAPI** + **Pydantic v2** + **orjson** |
| LLM | **Groq Async SDK** (+ Mistral optional) + **tenacity** retries |
| RAG | **PyMuPDF** + **LangChain text-splitters** + **Chroma** |
| Web search | **duckduckgo-search** (free) / Tavily optional |
| Lint | **Ruff** |

## Agents

| Agent | Role | Owner |
|-------|------|-------|
| `orchestrator.py` + `llm.py` + `api/` | Pipeline / API glue | **Wejden** |
| `factcheck.py` | **Fake-news / fact corrector** | Mave |
| `reviewer.py` | **Rédaction corrector** | Emna |
| `analyze.py` + `rag/` | Analyse + RAG PDFs | Eya |
| `search.py` | Web search | Mave |
| `drafter.py` | Structured draft | Emna |
| `frontend/` | UI | **Lead (toi)** |

## Run

```bash
cd backend
cp ../.env.example ../.env
# put GROQ_API_KEY in ../.env

# with uv (recommended)
uv venv && source .venv/bin/activate
uv pip install -r requirements.txt

# or pip
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt

uvicorn app.main:app --reload --app-dir .
# API: http://localhost:8000/docs
```
