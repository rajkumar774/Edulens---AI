"""
EduLens AI — SQLAlchemy ORM Models
Models for exam performance tracking with relationships
"""

from sqlalchemy import (
    Column, Integer, String, Float, Text, DateTime, ForeignKey, JSON
)
from sqlalchemy.orm import relationship
from datetime import datetime, timezone

from database import Base


class Student(Base):
    __tablename__ = "students"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100), nullable=False)
    email = Column(String(200), unique=True, nullable=True)
    grade = Column(String(20), nullable=True)
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))

    # Relationships
    test_attempts = relationship("TestAttempt", back_populates="student", cascade="all, delete-orphan")


class TestAttempt(Base):
    __tablename__ = "test_attempts"

    id = Column(Integer, primary_key=True, index=True)
    student_id = Column(Integer, ForeignKey("students.id"), nullable=False)
    test_name = Column(String(200), nullable=True)
    subject = Column(String(100), nullable=True)
    total_marks = Column(Float, default=0)
    marks_obtained = Column(Float, default=0)
    percentage = Column(Float, default=0)
    upload_type = Column(String(20), default="csv")  # csv, pdf, image
    raw_data = Column(JSON, nullable=True)  # parsed question-level data
    improvement_delta = Column(JSON, nullable=True)  # vs previous attempt
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))

    # Relationships
    student = relationship("Student", back_populates="test_attempts")
    concept_scores = relationship("ConceptScore", back_populates="test_attempt", cascade="all, delete-orphan")
    revision_plan = relationship("RevisionPlan", back_populates="test_attempt", uselist=False, cascade="all, delete-orphan")


class ConceptScore(Base):
    __tablename__ = "concept_scores"

    id = Column(Integer, primary_key=True, index=True)
    test_attempt_id = Column(Integer, ForeignKey("test_attempts.id"), nullable=False)
    topic = Column(String(200), nullable=False)
    subtopic = Column(String(200), nullable=True)
    concept = Column(String(200), nullable=True)
    score = Column(Float, default=0)  # 0-100
    max_marks = Column(Float, default=0)
    marks_obtained = Column(Float, default=0)
    frequency = Column(Integer, default=1)  # how often this concept appears
    weighted_score = Column(Float, default=0)  # frequency-weighted
    classification = Column(String(20), default="stable")  # critical, needs_work, stable, mastered
    prerequisite_concept = Column(String(200), nullable=True)
    is_root_cause = Column(Integer, default=0)  # 1 if this is a root gap
    trend = Column(String(20), nullable=True)  # improving, declining, stable

    # Relationships
    test_attempt = relationship("TestAttempt", back_populates="concept_scores")


class Resource(Base):
    __tablename__ = "resources"

    id = Column(Integer, primary_key=True, index=True)
    concept = Column(String(200), nullable=False)
    title = Column(String(300), nullable=False)
    resource_type = Column(String(50), default="article")  # video, article, practice
    url_search_term = Column(String(300), nullable=True)
    estimated_time_minutes = Column(Integer, default=15)
    why_this_helps = Column(Text, nullable=True)
    urgency_rank = Column(Integer, default=1)


class RevisionPlan(Base):
    __tablename__ = "revision_plans"

    id = Column(Integer, primary_key=True, index=True)
    test_attempt_id = Column(Integer, ForeignKey("test_attempts.id"), nullable=False)
    plan_data = Column(JSON, nullable=False)  # 7-day plan structure
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))

    # Relationships
    test_attempt = relationship("TestAttempt", back_populates="revision_plan")
