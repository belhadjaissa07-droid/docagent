# DocAgent — Multi-Agent Historical Fact & Writing System

> Nuit de l'Info — Challenge IA / LLM / RAG / Agentic AI  
> Standalone first → plug into the main app later via a stable API.

---

## 1. One-sentence pitch

**DocAgent** takes historical PDFs (2006–2026), combines them with live web search, **fact-checks** claims, then a **Drafter** + **Reviewer** produce **simple, human-readable, structured key events** for the user.

---

## 2. What we build (product)

### User flow

1. Upload / preload **PDFs** about historical events (2006 → 2026) → indexed in **RAG**.
2. User asks a question or picks a topic (e.g. “key events of 2015 in Europe”).
3. System **searches the web** + **retrieves PDF passages**.
4. **Fact-check** agent compares sources (PDF vs web) and keeps what is consistent / well-supported.
5. **Drafter** writes a clear, simple text (no complex jargon).
6. **Reviewer** checks readability, structure, and factual consistency → final result shown to the user.
7. User can **export** (Markdown / JSON).

No hard allowlist of events: the agents surface **what they find**, with sources and confidence when possible.

### Must-have (MVP)

| Feature | Done when |
|--------|-----------|
| Ingest PDFs into RAG | Query returns relevant chunks from 2006–2026 corpus |
| Web search in the pipeline | Agent returns live snippets + URLs |
| Fact-check | Issues / conflicts listed; trusted claims passed through |
| Drafter | Structured key events in **simple language** |
| Reviewer | Polished final text (readable, consistent) |
| Web UI | Upload / ask / see results + sources |
| Export | Markdown + JSON |

### Nice-to-have

- Diff between draft vs reviewed version
- Accept / reject individual events
- Chat follow-ups (“make shorter”, “focus on France”)
- Plug into main Nuit de l’Info app (`POST /api/process`) — **later**

### Locked decisions

| Decision | Choice |
|----------|--------|
| Team size | **5** |
| Domain | Historical events **2006–2026** |
| Knowledge | **PDFs = RAG** + **web search** |
| Writing | **Drafter** → **Reviewer** ; simple words, human-readable |
| LLM | Prefer **Groq (free tier)** for the night; Mistral if you have credits |
| Integration | Stable API now — wire main app **later** |

---

## 3. Multi-agent architecture

```
┌──────────────────────────────────────────────────────────────┐
│                         Web UI                               │
│     PDFs upload | Query | Key events | Sources | Export      │
└────────────────────────────┬─────────────────────────────────┘
                             │ POST /api/process
┌────────────────────────────▼─────────────────────────────────┐
│                      Orchestrator                            │
│         plan → call agents → merge → return package          │
└──┬──────────┬──────────┬──────────┬──────────┬───────────────┘
   │          │          │          │          │
   ▼          ▼          ▼          ▼          ▼
┌──────┐  ┌──────┐  ┌──────────┐  ┌────────┐  ┌──────────┐
│ RAG  │  │ Web  │  │ Fact-    │  │Drafter │  │ Reviewer │
│Agent │  │Search│  │ Checker  │  │ Agent  │  │  Agent   │
└──────┘  └──────┘  └──────────┘  └────────┘  └──────────┘
   │          │
   ▼          ▼
PDF vector   Tavily / DuckDuckGo / Serper
  store      (web search API)
```

### Agent jobs

| Agent | Job | Output |
|-------|-----|--------|
| **Orchestrator** | Run the pipeline, merge results | Final package for UI |
| **RAG** | Retrieve passages from historical PDFs | Chunks + scores + PDF source |
| **Web Search** | Find recent / external corroboration | Snippets + URLs |
| **Fact-Checker** | Compare RAG vs web; flag conflicts; keep supported claims | `claims[]`, `conflicts[]`, `confidence` |
| **Drafter** | Turn verified claims into **simple** structured text | Draft: title, key events, short summary |
| **Reviewer** | Simplify wording, fix structure, check consistency | Final readable document |

**Default pipeline:**  
RAG retrieve → Web search → Fact-check → Draft → Review → Show user.

### Writing rules (all writing agents)

- Short sentences.
- Everyday words (no academic jargon).
- One idea per bullet / event.
- Always attach **sources** when possible (PDF name or URL).
- Language: **French** UI + default output (switch later if needed).

---

## 4. Tech stack

| Layer | Choice | Why |
|-------|--------|-----|
| Frontend | React + Vite + Tailwind | Fast demo UI |
| Backend | FastAPI (Python) | RAG + agents ecosystem |
| Agents | Simple Python router (LangGraph only if stable early) | Less risk tonight |
| LLM | **Groq** free (`llama-3.3-70b`) primary; Mistral optional | Free API for the night |
| RAG | Chroma / FAISS + embeddings | Local PDF knowledge |
| PDF | `pypdf` / `pymupdf` | Extract text |
| Web search | Tavily (best DX) or Serper / DuckDuckGo | Fact-check fuel |
| Export | Markdown + JSON | Challenge requirement |

> One wrapper: `llm.chat(messages)`. Agents never hardcode a vendor.

---

## 5. Overnight timeline

| Phase | Time | Goal |
|-------|------|------|
| 0 Kickoff | 0:00–0:30 | Roles, keys (Groq + search), sample PDFs |
| 1 Skeleton | 0:30–2:00 | API + UI shell + fake `/process` |
| 2 RAG + Search | 2:00–5:00 | PDF ingest + retrieve + web search |
| 3 Fact-check + writers | 5:00–8:00 | Fact-checker, Drafter, Reviewer |
| 4 UI polish | 8:00–10:00 | Events list, sources, export |
| 5 Freeze + demo | 10:00–end | Rehearse 3-min story |

---

## 6. Team of 5 — roles

| # | Role | Owns |
|---|------|------|
| 1 | **Lead / Orchestrator** | Pipeline, schemas, LLM client, demo, API contract |
| 2 | **RAG / PDFs** | Ingest 2006–2026 PDFs, chunk, embed, retrieve |
| 3 | **Web Search + Fact-Checker** | Search API + compare sources + conflicts |
| 4 | **Drafter + Reviewer** | Simple structured writing + review pass |
| 5 | **Frontend** | Upload, query, events view, sources, export |

### Task checklists

#### 1 — Lead
- [ ] Freeze JSON contract (below)
- [ ] `llm.chat()` + env config
- [ ] Orchestrator wiring all 5 agents
- [ ] `POST /api/process`
- [ ] Demo script (3 min)

#### 2 — RAG / PDFs
- [ ] Upload + extract PDF text
- [ ] Chunk + embed + store
- [ ] `retrieve(query, k)` → passages with source/page
- [ ] Seed corpus: a few public PDFs / texts covering 2006–2026 topics
- [ ] Sample queries that hit the index

#### 3 — Web Search + Fact-Checker
- [ ] Web search tool (query → snippets + URLs)
- [ ] Fact-Checker: merge RAG + web evidence
- [ ] Output `claims[]` + `conflicts[]` + confidence
- [ ] Pass only supported / clearly sourced items to Drafter

#### 4 — Drafter + Reviewer
- [ ] Drafter: key events timeline + short summary (**simple words**)
- [ ] Reviewer: simplify, fix flow, keep structure
- [ ] Prompt rules: “write like for a 15-year-old reader”
- [ ] Structured sections ready for UI cards

#### 5 — Frontend
- [ ] PDF upload + topic / question input
- [ ] Show **key events** (date, title, short text)
- [ ] Show **sources** (PDF + web links)
- [ ] Show **conflicts / warnings** from fact-check
- [ ] Export MD / JSON
- [ ] Loading states for long pipeline

### Names (locked — swap only if skills don't match)

| Role | Name |
|------|------|
| Lead / Orchestrator | **toi (Lead)** |
| RAG / PDFs | **Eya Rhaiem** |
| Web Search + Fact-Checker | **Mave** |
| Drafter + Reviewer | **Emna** |
| Frontend | **Wejden** |

> If someone is clearly stronger elsewhere (e.g. Wejden prefers backend), swap now before coding starts.

---

## 6bis. Briefs to send colleagues (copy-paste)

### → Groupe

```
DocAgent — répartition (5)

Pipeline : PDFs(RAG) → Web search → Fact-check → Drafter → Reviewer → UI
Corpus : événements historiques 2006–2026
Style : phrases simples, événements clés + sources
LLM : Groq free (Mistral si crédits)
Intégration app principale : plus tard

Rôles :
- Lead : orchestrateur + API + démo
- Eya Rhaiem : RAG / PDFs
- Mave : Web Search + Fact-Checker
- Emna : Drafter + Reviewer
- Wejden : Frontend

Schéma JSON figé par le Lead — pas de change sans sync.
MVP démo > fancy. Bloqué 10 min = ping. On part.
```

### → Eya Rhaiem (RAG / PDFs)

```
Salut Eya — ton rôle DocAgent : RAG / PDFs (2006–2026)

Mission : transformer nos PDFs historiques en base RAG utilisable.

1. Upload PDF → extraction texte
2. Chunk + embeddings + vector store (Chroma/FAISS)
3. retrieve(query) → passages + nom du PDF + page si possible
4. Préparer 3–5 PDFs / textes démo sur des événements 2006–2026

DONE = on pose une question et on récupère des chunks pertinents.
Pas de web search (c’est Mave). Sync avec le Lead sur le format des rag_hits.
Bloqué > 10 min → ping le Lead.
```

### → Mave (Web Search + Fact-Checker)

```
Salut Mave — ton rôle DocAgent : Web Search + Fact-Checker

Mission : chercher sur le web et vérifier les faits vs les PDFs (RAG d’Eya).

1. Outil web_search(query) → snippets + URLs
2. Fact-Checker :
   - compare preuves RAG vs web
   - claims[] supportées
   - conflicts[] si contradiction
   - confidence (high/medium/low)
3. Ne passe à Emna (Drafter) que ce qui est assez solide

DONE = JSON claims + conflicts prêt pour l’écriture.
Sync format avec le Lead. Bloqué > 10 min → ping.
```

### → Emna (Drafter + Reviewer)

```
Salut Emna — ton rôle DocAgent : Drafter + Reviewer

Mission : écrire le résultat final, simple et structuré.

1. Drafter : à partir des claims de Mave →
   - titre
   - liste d’événements clés (date, titre, texte court)
   - résumé court
2. Reviewer : relire, simplifier, enlever jargon, corriger incohérences
3. Règle d’or : phrases courtes, mots simples, lisible par un non-expert
4. Sortie JSON (final.events) + Markdown

DONE = texte clair prêt pour Wejden (UI) + export.
Sync schéma avec le Lead. Bloqué > 10 min → ping.
```

### → Wejden (Frontend)

```
Salut Wejden — ton rôle DocAgent : Frontend

Mission : interface démo en français.

1. Upload PDF + champ question / thème
2. Afficher événements clés (date, titre, texte)
3. Afficher sources (PDF + liens web)
4. Afficher alertes / conflits fact-check
5. Export Markdown + JSON
6. Mock l’API au début si le backend n’est pas prêt

DONE = parcours démo cliquable de bout en bout.
Contrat JSON = Lead. Bloqué > 10 min → ping.
```

---

## 7. Shared JSON contract (freeze in hour 1)

```json
{
  "job_id": "uuid",
  "query": "Événements clés en Europe en 2015",
  "rag_hits": [
    { "text": "...", "source": "pdf_name.pdf", "page": 12, "score": 0.82 }
  ],
  "web_hits": [
    { "title": "...", "url": "https://...", "snippet": "..." }
  ],
  "claims": [
    {
      "id": "c1",
      "event_date": "2015-11-13",
      "statement": "...",
      "confidence": "high",
      "sources": ["pdf_name.pdf", "https://..."]
    }
  ],
  "conflicts": [
    {
      "id": "x1",
      "message": "Les dates diffèrent entre le PDF et le site Y",
      "sources": ["pdf_name.pdf", "https://..."]
    }
  ],
  "draft": {
    "title": "...",
    "summary": "...",
    "events": [
      { "date": "2015-11-13", "title": "...", "text": "Phrase simple.", "sources": [] }
    ]
  },
  "final": {
    "title": "...",
    "summary": "...",
    "events": [
      { "date": "2015-11-13", "title": "...", "text": "Phrase simple.", "sources": [] }
    ],
    "markdown": "# ..."
  }
}
```

---

## 8. Demo script (3 min)

1. Show 2–3 historical PDFs loaded in RAG (2006–2026).  
2. Ask: *« Quels sont les événements clés liés à [thème] ? »*  
3. Show sources: PDF chunks + web links.  
4. Show a conflict caught by the fact-checker (prepare one on purpose).  
5. Show final **simple** key-events list after Drafter → Reviewer.  
6. Export Markdown.

---

## 9. Repo layout (next step — not created yet)

```
docagent/
├── README.md
├── backend/
│   ├── app/
│   │   ├── main.py
│   │   ├── agents/          # rag, search, factcheck, drafter, reviewer, orchestrator
│   │   ├── rag/
│   │   └── schemas/
│   └── requirements.txt
├── frontend/
├── samples/                 # PDFs / texts 2006–2026
└── .env.example
```

---

## 10. Team rules

1. Fact-check **before** drafting.  
2. Simple language always.  
3. Every key event should carry sources when possible.  
4. MVP demo path is sacred.  
5. Main-app plug-in = later; keep `/api/process` clean.

---

## 11. Next steps

### ✅ Product vision locked
### ✅ Team assigned (Eya, Mave, Emna, Wejden)
### 🔜 Step 3 — Freeze JSON schema + scaffold repo folders
### Then: everyone codes in parallel
