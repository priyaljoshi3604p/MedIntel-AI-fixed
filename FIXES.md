# What was fixed / built in this pass (latest)

This pass focused on making the machine-learning/retrieval component real
and debugging the pipeline end-to-end by actually executing it (not just
compiling it), rather than touching UI/UX.

## Bugs found and fixed

- **`database/db.py` crashed with `sqlite3.OperationalError: no such table`**
  whenever a report was saved before FastAPI's `startup` event had created
  the schema (e.g. running the agent pipeline standalone/in a script or
  test, or any code path other than `uvicorn main:app`). `init_db()` was
  the *only* thing that created the tables. Fixed so `get_conn()` creates
  the schema itself (idempotently, once) the first time it's used, so the
  app is correct regardless of whether/when `init_db()` is called.
  Confirmed by running `agents/orchestrator.run_pipeline(...)` standalone
  end-to-end - it now runs, saves, and reads back a report correctly.
- **False "Emergency" triage escalation on negated symptoms**: the
  emergency-keyword check in `agents/symptom_agent.py` was a plain
  substring match, so text like `"no chest pain"` or `"denies difficulty
  breathing"` matched the keyword and forced the triage level to
  Emergency - the opposite of what the patient reported. This is a real
  correctness bug in a clinical triage tool. Added a small negation-aware
  check (looks for cues like "no", "not", "denies", "without", "ruled
  out" immediately before a matched keyword) so negated mentions no longer
  trigger escalation, while genuine positive mentions still do. Verified
  against a set of positive/negative phrasing test cases and confirmed the
  same case that used to reach "Emergency" (risk score 34, no vitals-based
  reason for it) now correctly reaches "Medium".
- **Knowledge retrieval was plain keyword-overlap counting, not actual
  ML/IR**: `services/rag_service.py` scored guideline documents by raw
  count of shared words with the query, so a query sharing only a common
  word (e.g. "patient") could rank the same as one sharing a rare, highly
  specific word (e.g. "anaphylaxis"). Rewritten to a real TF-IDF vector
  space model with cosine similarity ranking (stdlib `math`/`collections`
  only, no extra dependency): terms are weighted down by how common they
  are across the corpus (IDF) and document vectors are L2-normalized so
  ranking reflects genuine relevance rather than document length or word
  frequency alone. Verified against several symptom queries (fever/cough/
  breathing, chest pain, hypertension, anaphylaxis, and a nonsense query)
  and confirmed each ranks the correct guideline file(s) first and the
  nonsense query returns no matches.

## Verified in this environment (this pass)

- Every backend `.py` file compiles (`py_compile`) after the changes.
- `agents/orchestrator.run_pipeline()` was executed standalone multiple
  times end-to-end with different payloads (normal vitals, abnormal
  vitals, negated symptoms, emergency symptoms) and produced correct
  triage levels, risk scores, findings, and RAG snippets.
- `database/db.py` save/list/get for both reports and uploads confirmed
  working from a fresh (non-existent) database file.
- `services/pdf_service.generate_report_pdf` confirmed to produce a valid
  non-empty PDF file from a real report payload.
- `utils/helpers.safe_filename` / `classify_upload` confirmed to strip
  path-traversal attempts and correctly bucket image/pdf/audio/other
  extensions.
- Still not run in this sandbox (no network access here): `pip install`
  and `npm install`, and therefore the actual HTTP layer
  (FastAPI/Uvicorn) and the Vite dev server. Every route in
  `backend/api/*.py` was manually cross-checked line-by-line against
  `frontend/src/services/api.js` and the Pydantic schemas and matches.
  Run `./start.sh` (or `start.bat` on Windows) as the first step - it
  installs both sides for you.

# What was fixed / built in this pass (original)

This project started as a scaffold - most backend and frontend files were
empty placeholders (its own `docs/project_plan.md` said as much). This pass
implemented it into a working, connected full-stack app.

## Backend

- **Frontend/backend were disconnected**: routers were mounted with no
  `/api` prefix while the frontend (and `docs/api_documentation.md`) expect
  everything under `/api`. Fixed in `main.py`.
- **No CORS middleware**: the browser would have blocked every request from
  the Vite dev server regardless of the prefix fix. Added `CORSMiddleware`.
- **`python main.py` didn't work**: no `if __name__ == "__main__"` block
  existed despite the README instructing that command. Added it.
- **`gemini_service.py` crashed the whole app on import** if
  `GEMINI_API_KEY` was missing (`raise Exception(...)` at module level).
  Now fails soft per-request instead.
- **`/analyze` ignored almost everything**: it took a single free-text
  `prompt` string and forwarded it straight to Gemini. It never used vitals,
  structured symptoms, uploaded files, or any of the 9 agent classes -
  all of which existed only as unused placeholders. Rewrote it to run a
  real pipeline (`agents/orchestrator.py`, new file) through intake ->
  vitals -> symptoms -> vision -> knowledge (RAG) -> decision -> drug
  safety notes -> explanation -> report.
- **`/reports` always returned `[]`**: nothing was ever persisted. Added a
  SQLite layer (`database/db.py`, stdlib only) and reports are now saved
  and listable/retrievable/downloadable as PDF.
- **`/upload` had no validation**: any file type/size, raw client filename
  used as the on-disk path (traversal/overwrite risk). Added extension
  allow-list, size limit, random IDs, and category subfolders.
- **`services/ocr_service.py`, `vision_service.py`, `speech_service.py`,
  `pdf_service.py`, `rag_service.py`** were all empty files. Implemented all
  five (Gemini-based OCR/vision/audio understanding, `pypdf` text
  extraction + `reportlab` PDF report generation, keyword-based RAG over
  `datasets/medical_guidelines/*.txt`, which was also empty and now has 6
  sample guideline documents).
- **`requirements.txt`** only listed 3 packages despite the code importing
  many more. Filled in the real dependency list.
- Added `models/schemas.py` (Pydantic request/response models) so the API
  validates input instead of trusting raw dicts.

## Frontend

- **`vite.config.js` never registered the React plugin** - JSX would not
  have compiled at all. Added `@vitejs/plugin-react` and a dev proxy so the
  app can call `/api/...` without hardcoding a host/port.
- **Missing `index.html`** - Vite needs this at the project root to boot;
  it didn't exist. Added it.
- **`package.json` was missing `react-router-dom`** even though a
  multi-page (`pages/`) structure existed. Added it, plus the missing
  `@vitejs/plugin-react` dev dependency.
- **Every page and component was an empty file** (`App.jsx` was a single
  placeholder `<div>`). Built out all 4 pages (Dashboard, Analyze, Reports,
  Settings) and all 9 components, wired to the backend via a new
  `src/services/api.js` client (the old one only had a single `healthCheck`
  function pointed at a route the backend didn't expose).

## Verified in this environment

- Every backend `.py` file compiles (`py_compile`).
- The full agent pipeline was executed standalone end-to-end (intake ->
  vitals -> symptoms -> RAG retrieval -> decision -> drug notes ->
  explanation -> report), including SQLite save/list/read - confirmed
  correct triage escalation and guideline retrieval.
- Every `.jsx` file was parsed and the app was bundled with esbuild,
  resolving all imports across all 15 files with zero errors.
- Full `npm install` / `pip install` could **not** be run here (no network
  access in this sandbox) - run them yourself as the first setup step.

## One thing you should do

`backend/.env` contains a live Gemini API key that was included in the
files you uploaded. Treat it as exposed and rotate it in Google AI Studio.

## front.zip could not be used

`front.zip` contained a `.rar` archive (with a `.git` and `.venv` inside)
that this environment has no tool to extract and no internet access to
fetch one. Since `whatcom.zip` already contained a full `frontend/` for the
same project, everything above was built on top of that instead.
