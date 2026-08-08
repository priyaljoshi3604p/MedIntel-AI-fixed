"""Analysis endpoint - this is the core of the app.

Fixes vs. the original version:
- The old /analyze just forwarded a raw prompt string straight to Gemini
  and returned whatever came back - none of the agents, vitals logic, RAG
  knowledge base, or report storage were ever used.
- Now it runs the full agent pipeline (agents/orchestrator.py) using
  structured patient/vitals/symptom/upload data, and persists a report.
"""
from fastapi import APIRouter, HTTPException

from agents.orchestrator import run_pipeline
from database.db import get_upload
from models.schemas import AnalyzeRequest, AnalyzeResponse
from utils.logger import get_logger

router = APIRouter()
logger = get_logger(__name__)


@router.post("/analyze", response_model=AnalyzeResponse)
def analyze(request: AnalyzeRequest):
    uploads = []
    for upload_id in request.upload_ids:
        record = get_upload(upload_id)
        if not record:
            raise HTTPException(status_code=404, detail=f"Unknown upload_id: {upload_id}")
        uploads.append({
            "id": record["id"],
            "path": record["stored_path"],
            "category": record["category"],
            "original_name": record["original_name"],
        })

    payload = {
        "patient": request.patient.model_dump(),
        "vitals": request.vitals.model_dump(),
        "symptoms": request.symptoms,
        "uploads": uploads,
    }

    try:
        report = run_pipeline(payload)
    except Exception as e:
        logger.exception("Analysis pipeline failed")
        raise HTTPException(status_code=500, detail=f"Analysis failed: {e}")

    return AnalyzeResponse(
        success=True,
        report_id=report["report_id"],
        triage_level=report["triage_level"],
        risk_score=report["risk_score"],
        summary=f"Triage level: {report['triage_level']}",
        findings=report["findings"],
        recommendations=report["recommendations"],
        explanation=report["explanation"],
        knowledge_snippets=report["knowledge_snippets"],
        agent_trace=report["agent_trace"],
        disclaimer=report["disclaimer"],
    )
