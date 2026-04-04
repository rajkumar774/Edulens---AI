"""
EduLens AI — Pydantic Schemas
Request/response models for API validation
"""

from pydantic import BaseModel, Field
from typing import Optional, List, Any
from datetime import datetime


# ---------- Student ----------
class StudentCreate(BaseModel):
    name: str
    email: Optional[str] = None
    grade: Optional[str] = None


class StudentResponse(BaseModel):
    id: int
    name: str
    email: Optional[str]
    grade: Optional[str]
    created_at: datetime

    class Config:
        from_attributes = True


# ---------- Upload ----------
class UploadResponse(BaseModel):
    upload_id: int
    student_id: int
    message: str
    questions_parsed: int
    file_type: str


# ---------- Concept Score ----------
class ConceptScoreResponse(BaseModel):
    id: int
    topic: str
    subtopic: Optional[str]
    concept: Optional[str]
    score: float
    weighted_score: float
    classification: str
    prerequisite_concept: Optional[str]
    is_root_cause: bool
    trend: Optional[str]
    frequency: int

    class Config:
        from_attributes = True


# ---------- Analysis ----------
class AnalysisResponse(BaseModel):
    student: StudentResponse
    attempt_id: int
    test_name: Optional[str]
    subject: Optional[str]
    total_marks: float
    marks_obtained: float
    percentage: float
    concept_scores: List[ConceptScoreResponse]
    prerequisite_graph: dict  # adjacency list
    improvement_delta: Optional[dict]
    summary: dict  # counts per classification


# ---------- Resource ----------
class ResourceResponse(BaseModel):
    concept: str
    title: str
    resource_type: str
    url_search_term: Optional[str]
    estimated_time_minutes: int
    why_this_helps: Optional[str]
    urgency_rank: int

    class Config:
        from_attributes = True


# ---------- Revision Plan ----------
class RevisionPlanDay(BaseModel):
    day: int
    date: Optional[str]
    concepts: List[str]
    activities: List[str]
    time_allocation: str
    reasoning: str


class RevisionPlanResponse(BaseModel):
    attempt_id: int
    student_name: str
    plan: List[RevisionPlanDay]
    resources: List[ResourceResponse]
    created_at: datetime


# ---------- Health ----------
class HealthResponse(BaseModel):
    status: str = "healthy"
    app: str = "EduLens AI"
    version: str = "1.0.0"
