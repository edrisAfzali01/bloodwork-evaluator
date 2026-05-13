from typing import List, Optional, Literal
from pydantic import BaseModel, Field


class PatientContext(BaseModel):
    age: Optional[int] = Field(default=None, ge=0, le=120)
    sex: Optional[Literal["male", "female", "other"]] = None


class LabResultInput(BaseModel):
    name: str
    value: float
    unit: str


class AnalyzeRequest(BaseModel):
    patient_context: Optional[PatientContext] = None
    results: List[LabResultInput]


class AnalyzedMarker(BaseModel):
    name: str
    display_name: str
    value: float
    unit: str
    status: Literal["low", "normal", "high", "unknown"]
    category: str
    message: str
    reference_range: str


class AnalyzeResponse(BaseModel):
    summary: str
    markers: List[AnalyzedMarker]
    disclaimer: str