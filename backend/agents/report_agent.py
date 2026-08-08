"""Compiles the full pipeline output into a persisted Report and, on
request, a downloadable PDF."""
import os

from database.db import save_report
from services.pdf_service import generate_report_pdf
from utils.constants import DISCLAIMER
from utils.helpers import new_id, now_iso, safe_filename


class ReportAgent:
    def __init__(self):
        self.name = "ReportAgent"

    def process(self, case: dict, decision: dict, knowledge: dict,
                drug: dict, explanation: dict, agent_trace: list) -> dict:
        report_id = new_id("rpt_")
        created_at = now_iso()
        recommendations = list(drug.get("notes", []))

        summary = (
            f"Triage level: {decision['triage_level']}. "
            f"{len(decision['findings'])} finding(s) identified."
        )

        payload = {
            "report_id": report_id,
            "created_at": created_at,
            "patient": case.get("patient", {}),
            "vitals": case.get("vitals", {}),
            "symptoms": case.get("symptoms", ""),
            "triage_level": decision["triage_level"],
            "risk_score": decision["risk_score"],
            "findings": decision["findings"],
            "recommendations": recommendations,
            "explanation": explanation.get("explanation", ""),
            "knowledge_snippets": knowledge.get("snippets", []),
            "agent_trace": agent_trace,
            "disclaimer": DISCLAIMER,
        }

        save_report(
            report_id=report_id,
            created_at=created_at,
            patient_name=case.get("patient", {}).get("name", ""),
            triage_level=decision["triage_level"],
            summary=summary,
            payload=payload,
        )

        return {"status": "ok", "message": "Report saved", "report": payload}

    def render_pdf(self, report: dict) -> str:
        filename = safe_filename(f"{report['report_id']}.pdf")
        output_path = os.path.join("uploads", "temp", filename)
        return generate_report_pdf(report, output_path)
