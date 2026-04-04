"""
EduLens AI — Upload Router
Handles file uploads (CSV, PDF, image) and triggers analysis pipeline
"""

import os
import shutil
import tempfile
from fastapi import APIRouter, UploadFile, File, Form, Depends, HTTPException
from sqlalchemy.orm import Session

from database import get_db
from models import Student, TestAttempt, ConceptScore
from schemas import UploadResponse
from services.csv_parser import parse_csv
from services.scoring import calculate_concept_scores, classify_weakness
from services.prerequisite_graph import build_prerequisite_graph

router = APIRouter()

ALLOWED_EXTENSIONS = {".csv", ".pdf", ".png", ".jpg", ".jpeg"}
MAX_FILE_SIZE = 10 * 1024 * 1024  # 10MB


@router.post("/upload", response_model=UploadResponse)
async def upload_file(
    file: UploadFile = File(...),
    student_name: str = Form(default="Demo Student"),
    student_email: str = Form(default=None),
    test_name: str = Form(default="Test"),
    subject: str = Form(default="General"),
    db: Session = Depends(get_db),
):
    """
    Upload a test result file (CSV, PDF, or scanned image).
    Parses the file, runs scoring, and stores results.
    """
    # Validate file extension
    ext = os.path.splitext(file.filename)[1].lower()
    if ext not in ALLOWED_EXTENSIONS:
        raise HTTPException(
            status_code=400,
            detail=f"Unsupported file type '{ext}'. Allowed: {', '.join(ALLOWED_EXTENSIONS)}"
        )

    # Read file content
    content = await file.read()
    if len(content) > MAX_FILE_SIZE:
        raise HTTPException(status_code=400, detail="File too large. Maximum size is 10MB.")
    if len(content) == 0:
        raise HTTPException(status_code=400, detail="File is empty.")

    # Get or create student
    student = db.query(Student).filter(Student.name == student_name).first()
    if not student:
        student = Student(name=student_name, email=student_email)
        db.add(student)
        db.commit()
        db.refresh(student)

    # Process based on file type
    try:
        if ext == ".csv":
            parsed = parse_csv(content)
            upload_type = "csv"
        elif ext == ".pdf":
            from services.gemini_vision import extract_from_pdf
            parsed = await extract_from_pdf(content)
            upload_type = "pdf"
        else:
            from services.gemini_vision import extract_from_image
            parsed = await extract_from_image(content)
            upload_type = "image"
    except ValueError as e:
        raise HTTPException(status_code=422, detail=str(e))
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"File processing failed: {str(e)}. For CSV uploads, ensure columns include: topic, marks_obtained, max_marks."
        )

    # Create test attempt
    attempt = TestAttempt(
        student_id=student.id,
        test_name=test_name,
        subject=subject,
        total_marks=parsed["total_max"],
        marks_obtained=parsed["total_obtained"],
        percentage=parsed["percentage"],
        upload_type=upload_type,
        raw_data=parsed["questions"],
    )
    db.add(attempt)
    db.commit()
    db.refresh(attempt)

    # Calculate and store concept scores
    concept_scores = calculate_concept_scores(parsed["questions"])
    for cs in concept_scores:
        score_record = ConceptScore(
            test_attempt_id=attempt.id,
            topic=cs["topic"],
            subtopic=cs.get("subtopic", "General"),
            concept=cs.get("concept", cs["topic"]),
            score=cs["score"],
            max_marks=cs["max_marks"],
            marks_obtained=cs["marks_obtained"],
            frequency=cs["frequency"],
            weighted_score=cs["weighted_score"],
            classification=cs["classification"],
        )
        db.add(score_record)

    db.commit()

    # Build prerequisite graph async (Phase 3 — Gemini)
    try:
        from services.concept_mapper import map_concepts_async
        import asyncio
        weak_concepts = [cs for cs in concept_scores if cs["classification"] in ("critical", "needs_work")]
        if weak_concepts:
            asyncio.create_task(
                _enrich_with_ai(attempt.id, weak_concepts, db)
            )
    except Exception:
        pass  # AI enrichment is optional; scoring still works without it

    return UploadResponse(
        upload_id=attempt.id,
        student_id=student.id,
        message=f"Successfully processed {parsed['total_questions']} questions. Score: {parsed['percentage']}%",
        questions_parsed=parsed["total_questions"],
        file_type=upload_type,
    )


async def _enrich_with_ai(attempt_id: int, weak_concepts: list, db: Session):
    """Background task: enrich concept scores with AI-generated prerequisites and root causes."""
    try:
        from services.concept_mapper import map_concepts
        from services.root_cause import analyze_root_causes

        # Map concepts to prerequisites
        mapped = await map_concepts(weak_concepts)

        # Analyze root causes
        root_causes = await analyze_root_causes(mapped)

        # Update DB records
        for rc in root_causes:
            score = db.query(ConceptScore).filter(
                ConceptScore.test_attempt_id == attempt_id,
                ConceptScore.topic == rc["topic"]
            ).first()
            if score:
                score.prerequisite_concept = rc.get("prerequisite_concept")
                score.is_root_cause = 1 if rc.get("is_root_cause") else 0

        db.commit()
    except Exception as e:
        print(f"AI enrichment failed: {e}")
