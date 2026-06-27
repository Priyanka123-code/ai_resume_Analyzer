"""Validated data structures shared by the UI and services."""

from datetime import datetime
from uuid import UUID, uuid4

from pydantic import BaseModel, Field, field_validator


class AnalysisRequest(BaseModel):
    """The normalized data required for a resume analysis."""

    resume_text: str = Field(min_length=30)
    job_description: str = Field(min_length=30)
    resume_name: str = Field(min_length=1, max_length=255)

    @field_validator("resume_text", "job_description")
    @classmethod
    def non_empty_text(cls, value: str) -> str:
        cleaned = value.strip()
        if not cleaned:
            raise ValueError("Text cannot be empty.")
        return cleaned


class Improvement(BaseModel):
    area: str
    recommendation: str
    priority: str = Field(pattern="^(high|medium|low)$")


class AnalysisReport(BaseModel):
    """JSON contract returned by Gemini and displayed by Streamlit."""

    id: UUID = Field(default_factory=uuid4)
    created_at: datetime = Field(default_factory=datetime.utcnow)
    resume_name: str
    compatibility_score: int = Field(ge=0, le=100)
    summary: str = Field(min_length=1)
    matched_skills: list[str] = Field(default_factory=list)
    missing_skills: list[str] = Field(default_factory=list)
    strengths: list[str] = Field(default_factory=list)
    improvements: list[Improvement] = Field(default_factory=list)
    ats_recommendations: list[str] = Field(default_factory=list)
