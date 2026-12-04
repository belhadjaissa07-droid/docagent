#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/../backend"
if [[ ! -d .venv ]]; then
  python3.12 -m venv .venv
  source .venv/bin/activate
  pip install -U pip
  pip install -r requirements.txt
else
  source .venv/bin/activate
fi
mkdir -p data/chroma data/uploads
exec uvicorn app.main:app --reload --host 0.0.0.0 --port 8000 --app-dir .
