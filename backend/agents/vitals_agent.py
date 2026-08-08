"""Flags out-of-range vital signs against reference ranges."""
from utils.constants import VITALS_RANGES


class VitalsAgent:
    def __init__(self):
        self.name = "VitalsAgent"

    def process(self, vitals: dict) -> dict:
        flags = []
        risk_score = 0

        def check(key, value, label, unit):
            nonlocal risk_score
            if value is None:
                return
            rng = VITALS_RANGES[key]
            if value < rng["low"]:
                flags.append(f"{label} is low ({value}{unit}, normal {rng['low']}-{rng['high']}{unit})")
                risk_score += 15
            elif value > rng["high"]:
                flags.append(f"{label} is high ({value}{unit}, normal {rng['low']}-{rng['high']}{unit})")
                risk_score += 15

        check("temperature", vitals.get("temperature"), "Temperature", "C")
        check("heart_rate", vitals.get("heart_rate"), "Heart rate", " bpm")
        check("oxygen_saturation", vitals.get("oxygen_saturation"), "Oxygen saturation", "%")
        check("systolic", vitals.get("systolic"), "Systolic blood pressure", " mmHg")
        check("diastolic", vitals.get("diastolic"), "Diastolic blood pressure", " mmHg")

        spo2 = vitals.get("oxygen_saturation")
        if spo2 is not None and spo2 < 92:
            risk_score += 25  # extra weight - low SpO2 is a strong danger signal

        risk_score = min(risk_score, 100)
        return {
            "status": "ok",
            "message": f"Checked {sum(1 for v in vitals.values() if v is not None)} vital(s)",
            "flags": flags,
            "risk_score": risk_score,
        }
