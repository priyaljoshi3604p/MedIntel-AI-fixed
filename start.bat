@echo off
REM One-shot setup + launch for MedIntel AI (Windows).

echo == MedIntel AI setup ==

cd backend
if not exist .venv (
  echo -> Creating Python virtual environment...
  python -m venv .venv
)
call .venv\Scripts\activate.bat
echo -> Installing backend dependencies...
pip install -q --upgrade pip
pip install -q -r requirements.txt

if not exist .env (
  copy .env.example .env
  echo -> Created backend\.env from example. Add your GEMINI_API_KEY before analyzing real cases.
)

echo -> Starting backend on http://localhost:8000 ...
start "MedIntel Backend" cmd /k "call .venv\Scripts\activate.bat && uvicorn main:app --host 0.0.0.0 --port 8000 --reload"

cd ..\frontend
if not exist node_modules (
  echo -> Installing frontend dependencies...
  call npm install
)

echo -> Starting frontend on http://localhost:5173 ...
echo Backend:  http://localhost:8000/docs
echo Frontend: http://localhost:5173
call npm run dev
