"""MedIntel-AI backend entrypoint.

Fixes vs. the original version:
- Routers were mounted with no prefix while the frontend (and the project's
  own docs/api_documentation.md) expect everything under /api - this is the
  main reason the frontend previously couldn't talk to the backend.
- No CORS middleware existed, so any browser-based frontend running on a
  different port (e.g. Vite's default :5173) would have every request
  blocked by the browser regardless of the prefix fix above.
- README says to run this with `python main.py`, but there was no
  `if __name__ == "__main__"` block, so that instruction didn't work.
- Added a startup hook to initialize the SQLite database.
"""
import os

from dotenv import load_dotenv
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

load_dotenv()

from api.upload import router as upload_router
from api.analyze import router as analyze_router
from api.reports import router as reports_router
from api.health import router as health_router
from database.db import init_db

app = FastAPI(
    title="MedIntel AI",
    version="1.0.0",
    description="AI-assisted medical intake, triage and analysis backend.",
)

_default_origins = "http://localhost:5173,http://127.0.0.1:5173"
origins = [o.strip() for o in os.getenv("FRONTEND_ORIGIN", _default_origins).split(",") if o.strip()]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(health_router, prefix="/api", tags=["health"])
app.include_router(upload_router, prefix="/api", tags=["upload"])
app.include_router(analyze_router, prefix="/api", tags=["analyze"])
app.include_router(reports_router, prefix="/api", tags=["reports"])


@app.on_event("startup")
def on_startup():
    init_db()


@app.get("/")
def home():
    return {"message": "Welcome to MedIntel AI Backend!", "docs": "/docs"}


if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host="0.0.0.0", port=int(os.getenv("PORT", "8000")), reload=True)
