"""Extracts structured signal from free-text symptom descriptions."""
import re

from services.gemini_service import ask_gemini, is_configured
from utils.constants import EMERGENCY_SYMPTOM_KEYWORDS

# Cues that negate whatever comes shortly after them. Checked in a small
# window immediately before a matched emergency keyword so that e.g. "no
# chest pain" or "denies difficulty breathing" does not wrongly trigger an
# Emergency triage escalation - a plain substring match on the keyword list
# alone cannot tell "chest pain" from "no chest pain" apart, which is a
# meaningful correctness bug in a triage tool.
_NEGATION_CUES = (
    "no ", "not ", "denies", "denied", "without", "negative for",
    "absence of", "no evidence of", "no signs of", "rules out", "ruled out",
    "no history of",
)
_NEGATION_WINDOW = 30  # characters of context to look back for a negation cue


def _has_emergency_signal(lower_text: str) -> bool:
    for kw in EMERGENCY_SYMPTOM_KEYWORDS:
        for match in re.finditer(re.escape(kw), lower_text):
            window_start = max(0, match.start() - _NEGATION_WINDOW)
            window = lower_text[window_start:match.start()]
            if not any(cue in window for cue in _NEGATION_CUES):
                return True
    return False


class SymptomAgent:
    def __init__(self):
        self.name = "SymptomAgent"

    def process(self, symptoms_text: str) -> dict:
        if not symptoms_text:
            return {"status": "ok", "message": "No symptoms provided", "tags": [],
                    "emergency": False, "risk_score": 0, "summary": ""}

        lower = symptoms_text.lower()
        emergency = _has_emergency_signal(lower)

        summary = ""
        if is_configured():
            prompt = (
                "A patient describes these symptoms:\n"
                f'"{symptoms_text}"\n\n'
                "In 1-2 short sentences, neutrally summarize the key symptoms "
                "for a clinician's quick review. Do not diagnose."
            )
            summary = ask_gemini(prompt)

        tags = [w for w in ["fever", "cough", "headache", "nausea", "vomiting",
                             "dizziness", "fatigue", "pain", "rash", "swelling"]
                if w in lower]

        risk_score = 40 if emergency else (10 * len(tags))
        return {
            "status": "ok",
            "message": "Symptom text analyzed",
            "tags": tags,
            "emergency": emergency,
            "risk_score": min(risk_score, 100),
            "summary": summary,
        }
