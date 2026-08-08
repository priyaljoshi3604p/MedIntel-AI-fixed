"""Combines vitals risk, symptom risk, and emergency keyword flags into a
single triage level and overall risk score."""
from utils.constants import TRIAGE_LOW, TRIAGE_MEDIUM, TRIAGE_HIGH, TRIAGE_EMERGENCY


class DecisionAgent:
    def __init__(self):
        self.name = "DecisionAgent"

    def process(self, vitals_result: dict, symptom_result: dict) -> dict:
        vitals_score = vitals_result.get("risk_score", 0)
        symptom_score = symptom_result.get("risk_score", 0)
        emergency = symptom_result.get("emergency", False)

        # Weighted combination, capped at 100.
        risk_score = min(round(vitals_score * 0.6 + symptom_score * 0.4), 100)

        if emergency or risk_score >= 75:
            triage_level = TRIAGE_EMERGENCY if emergency else TRIAGE_HIGH
        elif risk_score >= 50:
            triage_level = TRIAGE_HIGH
        elif risk_score >= 20:
            triage_level = TRIAGE_MEDIUM
        else:
            triage_level = TRIAGE_LOW

        findings = list(vitals_result.get("flags", []))
        if symptom_result.get("summary"):
            findings.append(symptom_result["summary"])
        if emergency:
            findings.append("Symptom description contains emergency warning keywords.")
        if not findings:
            findings.append("No significant abnormalities detected from the provided data.")

        return {
            "status": "ok",
            "message": f"Triage level determined: {triage_level}",
            "triage_level": triage_level,
            "risk_score": risk_score,
            "findings": findings,
        }
