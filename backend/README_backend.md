# DocAgent backend (Lead scope)

## Setup (Windows PowerShell)
```powershell
cd backend
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
Copy-Item .env.example .env      # then put GROQ_API_KEY in .env
```

## Run
```powershell
uvicorn app.main:app --reload    # http://127.0.0.1:8000/docs
```

## Test
```powershell
pytest -v
```

## Call the API
```powershell
$body = @{ query = "Les grandes avancées en santé de 2006 à 2046" } | ConvertTo-Json
Invoke-RestMethod -Method Post -Uri http://127.0.0.1:8000/api/process -ContentType "application/json; charset=utf-8" -Body $body | ConvertTo-Json -Depth 10
```

## Plugging a real agent (teammates)
Each agent file in `app/agents/` has `run(...)` (real, to implement) and `mock_run(...)`.
Keep the signature and return type unchanged (see `app/schemas/contract.py`), then set
`USE_MOCK_<AGENT>=false` in `.env`. Any exception or invalid output is handled by the orchestrator.

## Contract rules
- `reality`: `REAL` (2006-2026, PDF + web) or `CANON_FICTION` (2027-2046, PDFs only, never verified via web).
- Pipeline errors return HTTP 200 with `status: "error"` and `error{code,message,agent}`.
  Request validation errors return HTTP 422 and server crashes HTTP 500, both in the same ProcessResponse shape.
