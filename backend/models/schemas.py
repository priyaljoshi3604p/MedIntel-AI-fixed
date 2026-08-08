"""Pydantic request/response schemas used by the FastAPI routes.

Kept separate from models/*.py (plain dataclasses used internally by the
agents) so the API layer can validate incoming JSON independently of the
internal domain objects.
"""
from typing import List, Optional
from pydantic import BaseModel, Field


class VitalsIn(BaseModel):
    temperature: Optional[float] = Field(None, description="Body temperature in Celsius")
    heart_rate: Optional[int] = Field(None, description="Heart rate in bpm")
    systolic: Optional[int] = Field(None, description="Systolic blood pressure")
    diastolic: Optional[int] = Field(None, description="Diastolic blood pressure")
    oxygen_saturation: Optional[float] = Field(None, description="SpO2 percentage")


class PatientIn(BaseModel):
    name: Optional[str] = ""
    age: Optional[int] = None
    sex: Optional[str] = ""
    history: Optional[str] = ""


class AnalyzeRequest(BaseModel):
    patient: PatientIn = PatientIn()
    vitals: VitalsIn = VitalsIn()
    symptoms: str = ""
    upload_ids: List[str] = []


class UploadResponse(BaseModel):
    upload_id: str
    filename: str
    category: str
    message: str


class AgentTrace(BaseModel):
    agent: str
    status: str
    summary: str


class AnalyzeResponse(BaseModel):
    success: bool
    report_id: str
    triage_level: str
    risk_score: int
    summary: str
    findings: List[str]
    recommendations: List[str]
    explanation: str
    knowledge_snippets: List[str]
    agent_trace: List[AgentTrace]
    disclaimer: str
