# DocAgent — Intelligent Multi-Agent Document Editing System

> Nuit de l'Info 2026 — défi [DocAgent](https://www.nuitdelinfo.com/defis/01a1d982-924b-7b7d-b297-cd380d92dcf2)  
> Thème : **IA · LLM · RAG · Agentic AI**  
> Repo : https://github.com/belhadjaissa07-droid/docagent

**Status: MVP complete — demo-ready**

---

## Quick start

### 1) Backend (Python 3.12)

```bash
cd backend
python3.12 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp ../.env.example ../.env   # add GROQ_API_KEY if you have one
uvicorn app.main:app --reload --port 8000 --app-dir .
```

API docs: http://127.0.0.1:8000/docs

Or: `bash scripts/run_backend.sh`

### 2) Frontend

```bash
cd frontend
npm install
npm run dev
```

UI: http://127.0.0.1:5173

Or: `bash scripts/run_frontend.sh`

When the green status shows **Atelier connecté**, uncheck is automatic — live API is used.  
If offline, **Visite simulée** (mock) keeps the UI demoable.

---

## What it does

Museum-themed multi-agent assistant for historical archives **2006–2026**:

1. Import PDF/MD/TXT or paste text (**RAG**)
2. Web search + **fake-news / fact-check**
3. **Drafter** + **rédaction corrector** (correct / reformulate / simplify)
4. Diff **Accept / Reject** then export Markdown / JSON

---

## Team (5)

| Person | Role | Status |
|--------|------|--------|
| **Lead (toi)** | Frontend + demo | DONE |
| **Wejden** | Orchestrator + API + LLM | DONE |
| **Eya Rhaiem** | RAG + Analyze | DONE |
| **Mave** | Web search + Fact-check | DONE |
| **Emna** | Drafter + Reviewer | DONE |

---

## Challenge checklist

| Official need | Coverage |
|---------------|----------|
| Analyser | AnalyzeAgent |
| Améliorer (corriger/reformuler/simplifier) | Reviewer |
| Vérifier cohérence / manques | Fact-Checker |
| Structurer | Drafter events |
| Synthèse + export | final.markdown + MD/JSON buttons |
| Soumettre texte / importer doc | paste + upload |
| Assistant NL | question + intents |
| Diff avant validation | edits Accept/Reject |
| Multi-agents | orchestrator pipeline |
| RAG | Chroma + PyMuPDF |
| Intégration app principale | `POST /api/process` |

---

## Architecture

```
UI (React)
   ↓ POST /api/process
Orchestrator
   → Analyze → RAG → Web Search → Fact-Check → Drafter → Reviewer
```

| Agent | File | Owner |
|-------|------|-------|
| Orchestrator | `agents/orchestrator.py` | Wejden |
| Analyze | `agents/analyze.py` | Eya |
| RAG | `rag/*` + `agents/rag_agent.py` | Eya |
| Web Search | `agents/search.py` | Mave |
| Fact-Check (fake news) | `agents/factcheck.py` | Mave |
| Drafter | `agents/drafter.py` | Emna |
| Reviewer (rédaction) | `agents/reviewer.py` | Emna |

Works **with or without** `GROQ_API_KEY` (heuristics fallback). With a key, quality jumps.

---

## Stack

| Layer | Tech |
|-------|------|
| Frontend | React · Vite · Tailwind |
| API | FastAPI · Pydantic v2 · orjson |
| LLM | Groq Async SDK (+ Mistral optional) · tenacity |
| RAG | PyMuPDF · LangChain splitters · Chroma |
| Search | ddgs / DuckDuckGo · Tavily optional |

---

## Main API

- `GET /api/health`
- `POST /api/upload` — PDF/MD/TXT → RAG
- `POST /api/rag/index-text`
- `GET /api/rag/status`
- `POST /api/rag/seed`
- `POST /api/process` — body:

```json
{
  "query": "Événements clés 2008",
  "source_text": "",
  "user_intent": "full_pipeline",
  "accepted_edit_ids": []
}
```

`user_intent`: `full_pipeline` | `verify` | `correct` | `reformulate` | `simplify` | `summarize`

---

## Demo script (3 min)

1. Open UI — status **Atelier connecté**
2. Upload `samples/messy_notes_fr.txt` or paste it
3. Action **Authentifier** → conflicts / missing
4. Action **Visite guidée** → synthèse + diff
5. Accept edits → Export MD / JSON
6. Say: same `/api/process` plugs into the national app later

---

## Repo layout

```
docagent/
├── README.md
├── .env.example
├── docker-compose.yml
├── scripts/run_backend.sh
├── scripts/run_frontend.sh
├── samples/
├── backend/app/...
└── frontend/src/...
```

---

## Notes

- Prefer **Python 3.12** for the backend venv.
- `.env` is gitignored — never commit API keys.
- Integration with the main Nuit de l’Info app = call `POST /api/process`.
