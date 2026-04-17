@echo off
setlocal
if not exist .venv (
  py -m venv .venv
)
call .venv\Scripts\activate
python -m pip install --upgrade pip >nul
pip install -r requirements.txt
start "" "http://localhost:8000/docs"
uvicorn app.main:app --host 0.0.0.0 --port 8000
