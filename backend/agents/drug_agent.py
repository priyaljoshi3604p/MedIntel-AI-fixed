"""Offers general, non-prescriptive medication-category safety notes.

Deliberately conservative: it never recommends a specific dose or a
prescription medication. It only surfaces category-level, publicly known
safety considerations and always defers to a pharmacist/clinician.
"""

_CATEGORY_NOTES = {
    "fever": "Fever is commonly managed with rest, fluids, and OTC antipyretics "
             "(e.g. acetaminophen/paracetamol or ibuprofen) per package instructions; "
             "check for contraindications (e.g. liver/kidney disease, other medications) "
             "with a pharmacist first.",
    "pain": "Mild pain is commonly managed with OTC analgesics per package "
            "instructions; persistent or severe pain should be evaluated before "
            "repeated dosing.",
    "cough": "OTC cough/cold remedies may help mild symptoms; avoid combining "
             "multiple products with overlapping active ingredients.",
    "nausea": "Small, frequent fluids and bland food are commonly suggested for "
              "mild nausea; persistent vomiting needs clinical evaluation "
              "(risk of dehydration).",
    "rash": "Avoid new topical products until the rash is evaluated, especially "
            "if it is spreading, blistering, or accompanied by fever or swelling.",
}


class DrugAgent:
    def __init__(self):
        self.name = "DrugAgent"

    def process(self, symptom_tags: list, triage_level: str) -> dict:
        if triage_level in ("High", "Emergency"):
            return {
                "status": "ok",
                "message": "Medication guidance withheld due to triage urgency",
                "notes": [
                    "Given the urgency level, self-medication is not recommended - "
                    "seek clinical evaluation before taking any new medication.",
                ],
            }

        notes = [_CATEGORY_NOTES[tag] for tag in symptom_tags if tag in _CATEGORY_NOTES]
        if not notes:
            notes.append(
                "No specific medication category applies to the information provided. "
                "Consult a pharmacist or clinician before starting any new medication."
            )
        notes.append(
            "This is general educational information only, not a prescription or "
            "personalized medical advice."
        )
        return {"status": "ok", "message": f"{len(notes)} note(s) generated", "notes": notes}
