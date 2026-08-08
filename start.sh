#!/usr/bin/env bash
# One-shot setup + launch for MedIntel AI (macOS / Linux).
# Usage: ./start.sh
set -e

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

echo "== MedIntel AI setup =="

# --- Backend ---
cd "$ROOT_DIR/backend"
if [ ! -d ".venv" ]; then
  echo "-> Creating Python virtual environment..."
  python3 -m venv .venv
fi
source .venv/bin/activate
echo "-> Installing backend dependencies (this can take a minute)..."
pip install -q --upgrade pip
pip install -q -r requirements.txt

if [ ! -f ".env" ]; then
  cp .env.example .env
  echo "-> Created backend/.env from example. Add your GEMINI_API_KEY before analyzing real cases."
fi

echo "-> Starting backend on http://localhost:8000 ..."
(uvicorn main:app --host 0.0.0.0 --port 8000 --reload &) 
BACKEND_PID=$!

# --- Frontend ---
cd "$ROOT_DIR/frontend"
if [ ! -d "node_modules" ]; then
  echo "-> Installing frontend dependencies (this can take a minute)..."
  npm install
fi

echo "-> Starting frontend on http://localhost:5173 ..."
echo ""
echo "Backend:  http://localhost:8000/docs"
echo "Frontend: http://localhost:5173"
echo ""
npm run dev
