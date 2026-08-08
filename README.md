# MedIntel AI

MedIntel AI is a multimodal clinical decision-support console. Clinicians enter
patient info, vitals, symptoms, and optional attachments (images, PDFs,
audio); a multi-agent backend pipeline (intake → vitals → symptoms → vision →
knowledge/RAG → decision → drug safety → explanation → report) analyzes the
case with Gemini and returns a triage level, risk score, findings, and
recommendations, saved as a downloadable PDF report.

**This is a decision-support demo only — not a diagnostic device. It does not
replace licensed clinical judgment.**

---

## ⏱ Quickstart (~10–15 minutes)

**Requirements:** Python 3.10+, Node.js 18+, and a free [Gemini API key](https://aistudio.google.com/app/apikey).

### macOS / Linux
```bash
./start.sh
```

### Windows
```bat
start.bat
```

The script creates a Python virtual environment, installs backend and
frontend dependencies, copies `backend/.env.example` → `backend/.env`, and
launches both servers.

Then:
1. Open `backend/.env` and set `GEMINI_API_KEY=<your key>` (the app runs
   without it, but `/analyze` needs it for real AI results).
2. Restart `start.sh` / `start.bat` if you added the key after first launch.
3. Open **http://localhost:5173**.

### Manual setup (if you prefer separate terminals)

**Backend**
```bash
cd backend
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env             # then add your GEMINI_API_KEY
uvicorn main:app --reload
```

**Frontend** (new terminal)
```bash
cd frontend
npm install
npm run dev
```

Backend: http://localhost:8000/docs · Frontend: http://localhost:5173

---

## What's inside

```
MedIntel-AI/
├── backend/           FastAPI app — agents, RAG, OCR/vision/speech, PDF reports, SQLite
│   ├── agents/         intake, vitals, symptom, vision, knowledge, decision, drug, explanation, report + orchestrator
│   ├── api/             /api/health, /api/upload, /api/analyze, /api/reports
│   ├── services/        gemini_service, ocr/vision/speech (Gemini-based), rag_service, pdf_service
│   ├── database/         SQLite persistence for saved reports
│   └── main.py
├── frontend/          React 18 + Vite + Tailwind — Dashboard, Analyze, Reports, Settings
│   └── src/
├── datasets/          Sample medical guideline docs used by the RAG service
└── docs/              Architecture notes, API docs, project plan
```

## Tech stack

- **Backend:** FastAPI, Google Gemini (`google-genai`), SQLite, pypdf, reportlab, Pillow
- **Frontend:** React 18, Vite, Tailwind CSS, Framer Motion, Recharts, lucide-react, react-router-dom

## Key features

- Multi-agent triage pipeline with a visible agent trace
- Image / PDF / audio upload with Gemini-based OCR, vision, and speech understanding
- RAG-grounded recommendations sourced from `datasets/medical_guidelines`
- Auto-generated, downloadable PDF reports, listed and searchable in **Reports**
- Live backend health indicator and triage-distribution analytics on the **Dashboard**

## Security note

`backend/.env` is git-ignored and ships with a placeholder key
(`your_api_key_here`). Never commit a real API key — use `.env.example` as the
template and keep secrets local.

## Troubleshooting

| Symptom | Fix |
|---|---|
| Frontend shows "Backend offline" | Make sure `uvicorn` is running on port 8000 and `backend/.env`'s `FRONTEND_ORIGIN` includes `http://localhost:5173` |
| `/analyze` errors mentioning Gemini | Set a valid `GEMINI_API_KEY` in `backend/.env` and restart the backend |
| `npm run dev` fails to find Tailwind classes | Delete `frontend/node_modules` and re-run `npm install` |
| Port already in use | Change `PORT` in `backend/.env`, or stop the process using that port |

See `FIXES.md` for the history of what was implemented/fixed in this build,
and `docs/` for architecture and API details.
