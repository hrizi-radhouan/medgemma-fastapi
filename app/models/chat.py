
from pydantic import BaseModel, Field
from typing import Optional


class ChatRequest(BaseModel):

    question: str = Field(
        min_length=5,
        max_length=4000,
        description="Medical question"
    )


class MedicalCaseRequest(BaseModel):

    age: int = Field(
        ge=0,
        le=120,
        description="Patient age"
    )

    sex: Optional[str] = Field(
        default=None,
        description="Optional demographic information"
    )

    symptoms: list[str] = Field(
        min_length=1,
        max_length=20,
        description="List of reported symptoms"
    )

    medical_history: Optional[str] = Field(
        default=None,
        max_length=2000
    )

    duration: Optional[str] = Field(
        default=None,
        max_length=200
    )


class ChatResponse(BaseModel):

    status: str
    model: str
    answer: str


class MedicalCaseResponse(BaseModel):

    status: str
    model: str
    educational_summary: str
    missing_information: str
    safety_notes: str
