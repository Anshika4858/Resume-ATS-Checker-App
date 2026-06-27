from __future__ import annotations

from typing import Any, List, Optional

from pydantic import BaseModel, Field


class ScoreRequest(BaseModel):
    resume: str = Field(..., min_length=1)
    job_description: str = Field(..., min_length=1)


class ScoreResponse(BaseModel):
    score: float
    missing_keywords: List[str]
    suggestions: List[str]


class UploadResponse(BaseModel):
    extracted_text: str
    ats_score: float
    missing_keywords: List[str]
    suggestions: List[str]
    # Advanced fields (optional for backwards compatibility)
    detected_role: Optional[str] = None
    matched_keywords: Optional[List[str]] = None
    jd_keywords: Optional[List[str]] = None
    skill_matches: Optional[List[dict]] = None
    highlighted_resume_html: Optional[str] = None
    ai_suggestions: Optional[List[str]] = None
    improved_resume_text: Optional[str] = None


class HistoryItem(BaseModel):
    id: int
    score: float
    keywords: List[str]
    timestamp: str


class HistoryResponse(BaseModel):
    results: List[HistoryItem]


class JobsResponse(BaseModel):
    role: str
    location: str
    links: dict


class ErrorResponse(BaseModel):
    error: str

