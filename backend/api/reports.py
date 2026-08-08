"""Report listing/retrieval/download.

Fixes vs. the original version: this used to unconditionally return an
empty list - nothing was ever persisted. Reports are now saved by
ReportAgent (via api/analyze.py) into SQLite and are readable here.
"""
import os

from fastapi import APIRouter, HTTPException
from fastapi.responses import FileResponse

from agents.report_agent import ReportAgent
from database.db import get_report, list_reports

router = APIRouter()
_report_agent = ReportAgent()


@router.get("/reports")
def reports():
    return {"reports": list_reports()}


@router.get("/reports/{report_id}")
def report_detail(report_id: str):
    record = get_report(report_id)
    if not record:
        raise HTTPException(status_code=404, detail="Report not found")
    return record["payload"]


@router.get("/reports/{report_id}/pdf")
def report_pdf(report_id: str):
    record = get_report(report_id)
    if not record:
        raise HTTPException(status_code=404, detail="Report not found")

    path = _report_agent.render_pdf(record["payload"])
    if not os.path.exists(path):
        raise HTTPException(status_code=500, detail="Could not generate report file")

    media_type = "application/pdf" if path.endswith(".pdf") else "text/plain"
    return FileResponse(path, media_type=media_type, filename=os.path.basename(path))
