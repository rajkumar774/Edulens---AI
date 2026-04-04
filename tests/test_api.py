"""
EduLens AI — Backend Tests
Tests for API endpoints, scoring, and CSV parser
"""

import os
import sys
import pytest
from fastapi.testclient import TestClient

# Add backend to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'backend'))

from main import app
from services.scoring import calculate_concept_scores, classify_weakness
from services.csv_parser import parse_csv


client = TestClient(app)


# ===== Health Check =====
def test_health():
    response = client.get("/health")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "healthy"
    assert data["app"] == "EduLens AI"


def test_root():
    response = client.get("/")
    assert response.status_code == 200
    assert "EduLens AI" in response.json()["message"]


# ===== Upload =====
def test_upload_csv():
    csv_content = b"""question_id,topic,subtopic,marks_obtained,max_marks,time_spent_seconds
1,Physics,Optics,3,5,120
2,Physics,Mechanics,4,5,90
3,Mathematics,Algebra,2,5,150
4,Mathematics,Geometry,5,5,80
"""
    response = client.post(
        "/api/upload",
        files={"file": ("test.csv", csv_content, "text/csv")},
        data={"student_name": "Test Student", "test_name": "Unit Test", "subject": "Mixed"},
    )
    assert response.status_code == 200
    data = response.json()
    assert data["questions_parsed"] == 4
    assert data["file_type"] == "csv"


def test_upload_invalid_type():
    response = client.post(
        "/api/upload",
        files={"file": ("test.txt", b"hello", "text/plain")},
    )
    assert response.status_code == 400
    assert "Unsupported file type" in response.json()["detail"]


def test_upload_empty_file():
    response = client.post(
        "/api/upload",
        files={"file": ("test.csv", b"", "text/csv")},
    )
    assert response.status_code == 400


# ===== CSV Parser =====
def test_csv_parser_basic():
    csv = b"""topic,subtopic,marks_obtained,max_marks
Physics,Optics,3,5
Physics,Waves,1,5
Maths,Algebra,4,5
"""
    result = parse_csv(csv)
    assert result["total_questions"] == 3
    assert result["total_obtained"] == 8
    assert result["total_max"] == 15
    assert len(result["topic_scores"]) == 2  # Physics, Maths


def test_csv_parser_missing_topic():
    csv = b"""marks_obtained,max_marks
3,5
"""
    with pytest.raises(ValueError, match="topic"):
        parse_csv(csv)


def test_csv_parser_alternative_columns():
    csv = b"""subject,score,total_marks
Physics,3,5
Maths,4,5
"""
    result = parse_csv(csv)
    assert result["total_questions"] == 2


# ===== Scoring =====
def test_scoring_basic():
    questions = [
        {"topic": "Physics", "subtopic": "Optics", "marks_obtained": 3, "max_marks": 5},
        {"topic": "Physics", "subtopic": "Optics", "marks_obtained": 4, "max_marks": 5},
        {"topic": "Maths", "subtopic": "Algebra", "marks_obtained": 1, "max_marks": 5},
    ]
    scores = calculate_concept_scores(questions)
    assert len(scores) >= 2
    # All scores should have required fields
    for s in scores:
        assert "topic" in s
        assert "score" in s
        assert "classification" in s
        assert "weighted_score" in s


def test_scoring_all_zeros():
    questions = [
        {"topic": "Physics", "subtopic": "X", "marks_obtained": 0, "max_marks": 5},
    ]
    scores = calculate_concept_scores(questions)
    assert scores[0]["score"] == 0
    assert scores[0]["classification"] == "critical"


def test_scoring_perfect():
    questions = [
        {"topic": "Physics", "subtopic": "X", "marks_obtained": 5, "max_marks": 5},
    ]
    scores = calculate_concept_scores(questions)
    assert scores[0]["score"] == 100
    assert scores[0]["classification"] == "mastered"


def test_classify_weakness():
    assert classify_weakness(20) == "critical"
    assert classify_weakness(50) == "needs_work"
    assert classify_weakness(75) == "stable"
    assert classify_weakness(95) == "mastered"


def test_classify_boundaries():
    assert classify_weakness(0) == "critical"
    assert classify_weakness(40) == "critical"
    assert classify_weakness(41) == "needs_work"
    assert classify_weakness(65) == "needs_work"
    assert classify_weakness(66) == "stable"
    assert classify_weakness(85) == "stable"
    assert classify_weakness(86) == "mastered"
    assert classify_weakness(100) == "mastered"


# ===== Analysis Endpoint =====
def test_students_list():
    response = client.get("/api/students")
    assert response.status_code == 200
    assert isinstance(response.json(), list)
