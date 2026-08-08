"""Runs the full multi-agent pipeline for a single analysis request.

This is the piece that was completely missing before: every agent existed
as an isolated placeholder class that nothing ever called. This module is
what actually connects intake -> vitals -> symptoms -> vision -> knowledge
-> decision -> drug -> explanation -> report into one working flow, and is
what api/analyze.py calls.
"""
from agents.intake_agent import IntakeAgent
from agents.vitals_agent import VitalsAgent
from agents.symptom_agent import SymptomAgent
from agents.vision_agent import VisionAgent
from agents.knowledge_agent import KnowledgeAgent
from agents.decision_agent import DecisionAgent
from agents.drug_agent import DrugAgent
from agents.explanation_agent import ExplanationAgent
from agents.report_agent import ReportAgent

intake_agent = IntakeAgent()
vitals_agent = VitalsAgent()
symptom_agent = SymptomAgent()
vision_agent = VisionAgent()
knowledge_agent = KnowledgeAgent()
decision_agent = DecisionAgent()
drug_agent = DrugAgent()
explanation_agent = ExplanationAgent()
report_agent = ReportAgent()


def run_pipeline(payload: dict) -> dict:
    trace = []

    def record(agent_name, result):
        trace.append({
            "agent": agent_name,
            "status": result.get("status", "ok"),
            "summary": result.get("message", ""),
        })
        return result

    intake_result = record("IntakeAgent", intake_agent.process(payload))
    case = intake_result["case"]

    vitals_result = record("VitalsAgent", vitals_agent.process(case["vitals"]))
    symptom_result = record("SymptomAgent", symptom_agent.process(case["symptoms"]))

    image_paths = [u["path"] for u in case["uploads"] if u.get("category") == "images"]
    vision_result = record("VisionAgent", vision_agent.process(image_paths))

    query_terms = " ".join([case["symptoms"]] + vitals_result.get("flags", []))
    knowledge_result = record("KnowledgeAgent", knowledge_agent.process(query_terms))

    decision_result = record("DecisionAgent", decision_agent.process(vitals_result, symptom_result))

    if vision_result.get("descriptions"):
        for item in vision_result["descriptions"]:
            decision_result["findings"].append(f"Image finding: {item['description']}")

    drug_result = record("DrugAgent", drug_agent.process(symptom_result.get("tags", []), decision_result["triage_level"]))
    explanation_result = record(
        "ExplanationAgent",
        explanation_agent.process(case, decision_result["findings"], decision_result["triage_level"]),
    )

    report_result = record(
        "ReportAgent",
        report_agent.process(case, decision_result, knowledge_result, drug_result, explanation_result, trace),
    )

    return report_result["report"]
