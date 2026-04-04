"""
EduLens AI — Analysis Router
Returns concept scores, weakness map, and prerequisite graph for a student
"""

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import Optional

from database import get_db
from models import Student, TestAttempt, ConceptScore
from schemas import AnalysisResponse, ConceptScoreResponse, StudentResponse

router = APIRouter()


@router.get("/analysis/{student_id}")
async def get_analysis(
    student_id: int,
    attempt_id: Optional[int] = None,
    db: Session = Depends(get_db),
):
    """
    Get full analysis for a student.
    If attempt_id is provided, returns that specific attempt.
    Otherwise returns the latest attempt.
    """
    student = db.query(Student).filter(Student.id == student_id).first()
    if not student:
        raise HTTPException(status_code=404, detail="Student not found")

    # Get the specific or latest attempt
    if attempt_id:
        attempt = db.query(TestAttempt).filter(
            TestAttempt.id == attempt_id,
            TestAttempt.student_id == student_id
        ).first()
    else:
        attempt = db.query(TestAttempt).filter(
            TestAttempt.student_id == student_id
        ).order_by(TestAttempt.created_at.desc()).first()

    if not attempt:
        raise HTTPException(status_code=404, detail="No test attempts found for this student")

    # Get concept scores
    scores = db.query(ConceptScore).filter(
        ConceptScore.test_attempt_id == attempt.id
    ).all()

    # Build prerequisite graph (adjacency list)
    prereq_graph = {}
    for s in scores:
        if s.prerequisite_concept:
            prereq_graph[s.concept or s.topic] = s.prerequisite_concept

    # Classification summary
    summary = {"critical": 0, "needs_work": 0, "stable": 0, "mastered": 0}
    for s in scores:
        if s.classification in summary:
            summary[s.classification] += 1

    # Concept score responses
    concept_responses = []
    for s in scores:
        concept_responses.append(ConceptScoreResponse(
            id=s.id,
            topic=s.topic,
            subtopic=s.subtopic,
            concept=s.concept,
            score=s.score,
            weighted_score=s.weighted_score,
            classification=s.classification,
            prerequisite_concept=s.prerequisite_concept,
            is_root_cause=bool(s.is_root_cause),
            trend=s.trend,
            frequency=s.frequency,
        ))

    return AnalysisResponse(
        student=StudentResponse(
            id=student.id,
            name=student.name,
            email=student.email,
            grade=student.grade,
            created_at=student.created_at,
        ),
        attempt_id=attempt.id,
        test_name=attempt.test_name,
        subject=attempt.subject,
        total_marks=attempt.total_marks,
        marks_obtained=attempt.marks_obtained,
        percentage=attempt.percentage,
        concept_scores=concept_responses,
        prerequisite_graph=prereq_graph,
        improvement_delta=attempt.improvement_delta,
        summary=summary,
    )


@router.get("/students")
async def list_students(db: Session = Depends(get_db)):
    """List all students with their attempt counts."""
    students = db.query(Student).all()
    result = []
    for s in students:
        attempt_count = db.query(TestAttempt).filter(TestAttempt.student_id == s.id).count()
        result.append({
            "id": s.id,
            "name": s.name,
            "email": s.email,
            "grade": s.grade,
            "attempt_count": attempt_count,
            "created_at": s.created_at.isoformat() if s.created_at else None,
        })
    return result


@router.get("/attempts/{student_id}")
async def list_attempts(student_id: int, db: Session = Depends(get_db)):
    """List all test attempts for a student."""
    student = db.query(Student).filter(Student.id == student_id).first()
    if not student:
        raise HTTPException(status_code=404, detail="Student not found")

    attempts = db.query(TestAttempt).filter(
        TestAttempt.student_id == student_id
    ).order_by(TestAttempt.created_at.desc()).all()

    return [{
        "id": a.id,
        "test_name": a.test_name,
        "subject": a.subject,
        "total_marks": a.total_marks,
        "marks_obtained": a.marks_obtained,
        "percentage": a.percentage,
        "upload_type": a.upload_type,
        "created_at": a.created_at.isoformat() if a.created_at else None,
    } for a in attempts]
