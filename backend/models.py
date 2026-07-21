"""Pydantic response/request schemas."""
from pydantic import BaseModel
from typing import List, Optional
import datetime


class AnalysisResponse(BaseModel):
    id: int
    ats_score: float
    matched_skills: List[str]
    missing_skills: List[str]
    ai_feedback: str
    rewritten_resume: str

    class Config:
        from_attributes = True


class HistoryItem(BaseModel):
    id: int
    resume_filename: Optional[str]
    job_title: Optional[str]
    ats_score: float
    created_at: datetime.datetime

    class Config:
        from_attributes = True
