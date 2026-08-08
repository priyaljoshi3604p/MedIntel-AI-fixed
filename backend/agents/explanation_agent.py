"""Turns the technical findings into a plain-language explanation for the patient."""
from services.gemini_service import ask_gemini, is_configured


class ExplanationAgent:
    def __init__(self):
        self.name = "ExplanationAgent"

    def process(self, case: dict, findings: list, triage_level: str) -> dict:
        if not is_configured():
            explanation = (
                "Automated explanation is unavailable because the Gemini API key is "
                "not configured. Findings: " + "; ".join(findings)
            )
            return {"status": "degraded", "message": "Gemini not configured", "explanation": explanation}

        prompt = (
            "Explain the following medical intake findings to the patient in warm, "
            "plain, non-alarming language (2-4 sentences). Avoid jargon. Do not give "
            "a definitive diagnosis. End by clearly stating the recommended urgency "
            f"level: {triage_level}.\n\n"
            f"Patient-reported symptoms: {case.get('symptoms') or 'none provided'}\n"
            f"Findings: {'; '.join(findings)}"
        )
        explanation = ask_gemini(prompt)
        return {"status": "ok", "message": "Explanation generated", "explanation": explanation}
