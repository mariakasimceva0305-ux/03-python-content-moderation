#!/usr/bin/env bash
set -e
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip >/dev/null
pip install -r requirements.txt
xdg-open "http://localhost:8000/docs" >/dev/null 2>&1 || true
uvicorn app.main:app --host 0.0.0.0 --port 8000
