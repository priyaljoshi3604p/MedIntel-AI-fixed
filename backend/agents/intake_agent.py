"""Normalizes raw request data (patient info, vitals, symptoms, uploaded
files) into a single consistent 'case' dict the rest of the pipeline uses."""


class IntakeAgent:
    def __init__(self):
        self.name = "IntakeAgent"

    def process(self, payload: dict) -> dict:
        patient = payload.get("patient") or {}
        vitals = payload.get("vitals") or {}
        symptoms = (payload.get("symptoms") or "").strip()
        uploads = payload.get("uploads") or []

        case = {
            "patient": {
                "name": (patient.get("name") or "").strip() or "Unnamed patient",
                "age": patient.get("age"),
                "sex": (patient.get("sex") or "").strip(),
                "history": (patient.get("history") or "").strip(),
            },
            "vitals": {
                "temperature": vitals.get("temperature"),
                "heart_rate": vitals.get("heart_rate"),
                "systolic": vitals.get("systolic"),
                "diastolic": vitals.get("diastolic"),
                "oxygen_saturation": vitals.get("oxygen_saturation"),
            },
            "symptoms": symptoms,
            "uploads": uploads,
            "has_data": bool(symptoms or vitals or uploads),
        }
        return {"status": "ok", "message": "Intake normalized", "case": case}
