"""
EduLens AI — Demo Data Seeder
Creates realistic demo student profiles for presentation
"""

import sys
import os
sys.path.insert(0, os.path.dirname(__file__))

from database import engine, SessionLocal, Base
from models import Student, TestAttempt, ConceptScore, RevisionPlan
from datetime import datetime, timezone, timedelta
import json


def seed():
    """Seed the database with demo data: 1 student, 3 test attempts, improvement arc."""
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()

    # Clear existing demo data
    db.query(RevisionPlan).delete()
    db.query(ConceptScore).delete()
    db.query(TestAttempt).delete()
    db.query(Student).delete()
    db.commit()

    # Create demo student
    student = Student(
        name="Arjun Sharma",
        email="arjun@demo.edu",
        grade="Grade 10",
    )
    db.add(student)
    db.commit()
    db.refresh(student)

    now = datetime.now(timezone.utc)

    # ===== ATTEMPT 1: 2 months ago — baseline (weak in multiple areas) =====
    attempt1 = TestAttempt(
        student_id=student.id,
        test_name="Mid-Term Exam",
        subject="Physics & Mathematics",
        total_marks=100,
        marks_obtained=52,
        percentage=52.0,
        upload_type="csv",
        created_at=now - timedelta(days=60),
        raw_data=[],
    )
    db.add(attempt1)
    db.commit()
    db.refresh(attempt1)

    # Physics scores — mostly weak
    attempt1_scores = [
        ("Physics", "Optics", "Refraction", 30, "critical", "Wave Properties", 2),
        ("Physics", "Optics", "Lens Formula", 40, "critical", "Refraction", 1),
        ("Physics", "Waves", "Wave Properties", 25, "critical", None, 3),
        ("Physics", "Mechanics", "Newton's Laws", 70, "stable", None, 2),
        ("Physics", "Mechanics", "Friction", 55, "needs_work", "Newton's Laws", 2),
        ("Physics", "Thermodynamics", "Heat Transfer", 65, "needs_work", None, 1),
        # Maths scores — stronger
        ("Mathematics", "Algebra", "Quadratic Equations", 80, "stable", "Factorization", 3),
        ("Mathematics", "Algebra", "Factorization", 85, "stable", None, 2),
        ("Mathematics", "Geometry", "Triangles", 60, "needs_work", "Angles", 2),
        ("Mathematics", "Geometry", "Angles", 45, "needs_work", None, 2),
        ("Mathematics", "Trigonometry", "Trig Ratios", 50, "needs_work", "Triangles", 1),
    ]

    for topic, subtopic, concept, score, cls, prereq, freq in attempt1_scores:
        cs = ConceptScore(
            test_attempt_id=attempt1.id,
            topic=topic,
            subtopic=subtopic,
            concept=concept,
            score=score,
            max_marks=10 * freq,
            marks_obtained=score / 100 * 10 * freq,
            frequency=freq,
            weighted_score=score * (0.7 + 0.3 * freq / 3),
            classification=cls,
            prerequisite_concept=prereq,
            is_root_cause=1 if prereq is None and cls in ("critical", "needs_work") else 0,
        )
        db.add(cs)

    # ===== ATTEMPT 2: 1 month ago — physics improving, maths declining =====
    attempt2 = TestAttempt(
        student_id=student.id,
        test_name="Unit Test 2",
        subject="Physics & Mathematics",
        total_marks=100,
        marks_obtained=61,
        percentage=61.0,
        upload_type="csv",
        created_at=now - timedelta(days=30),
        raw_data=[],
        improvement_delta={
            "previous_attempt_id": attempt1.id,
            "overall_percentage_change": 9.0,
            "deltas": [],
        },
    )
    db.add(attempt2)
    db.commit()
    db.refresh(attempt2)

    attempt2_scores = [
        ("Physics", "Optics", "Refraction", 50, "needs_work", "Wave Properties", 2, "improving"),
        ("Physics", "Optics", "Lens Formula", 55, "needs_work", "Refraction", 1, "improving"),
        ("Physics", "Waves", "Wave Properties", 45, "needs_work", None, 3, "improving"),
        ("Physics", "Mechanics", "Newton's Laws", 78, "stable", None, 2, "improving"),
        ("Physics", "Mechanics", "Friction", 65, "needs_work", "Newton's Laws", 2, "improving"),
        ("Physics", "Thermodynamics", "Heat Transfer", 72, "stable", None, 1, "improving"),
        ("Mathematics", "Algebra", "Quadratic Equations", 72, "stable", "Factorization", 3, "declining"),
        ("Mathematics", "Algebra", "Factorization", 78, "stable", None, 2, "declining"),
        ("Mathematics", "Geometry", "Triangles", 55, "needs_work", "Angles", 2, "declining"),
        ("Mathematics", "Geometry", "Angles", 40, "critical", None, 2, "declining"),
        ("Mathematics", "Trigonometry", "Trig Ratios", 42, "needs_work", "Triangles", 1, "declining"),
    ]

    for topic, subtopic, concept, score, cls, prereq, freq, trend in attempt2_scores:
        cs = ConceptScore(
            test_attempt_id=attempt2.id,
            topic=topic,
            subtopic=subtopic,
            concept=concept,
            score=score,
            max_marks=10 * freq,
            marks_obtained=score / 100 * 10 * freq,
            frequency=freq,
            weighted_score=score * (0.7 + 0.3 * freq / 3),
            classification=cls,
            prerequisite_concept=prereq,
            is_root_cause=1 if prereq is None and cls in ("critical", "needs_work") else 0,
            trend=trend,
        )
        db.add(cs)

    # ===== ATTEMPT 3: Latest — physics strong, maths recovering =====
    attempt3 = TestAttempt(
        student_id=student.id,
        test_name="Pre-Board Exam",
        subject="Physics & Mathematics",
        total_marks=100,
        marks_obtained=73,
        percentage=73.0,
        upload_type="csv",
        created_at=now - timedelta(days=3),
        raw_data=[],
        improvement_delta={
            "previous_attempt_id": attempt2.id,
            "overall_percentage_change": 12.0,
            "deltas": [],
        },
    )
    db.add(attempt3)
    db.commit()
    db.refresh(attempt3)

    attempt3_scores = [
        ("Physics", "Optics", "Refraction", 75, "stable", "Wave Properties", 2, "improving"),
        ("Physics", "Optics", "Lens Formula", 70, "stable", "Refraction", 1, "improving"),
        ("Physics", "Waves", "Wave Properties", 68, "stable", None, 3, "improving"),
        ("Physics", "Mechanics", "Newton's Laws", 88, "mastered", None, 2, "improving"),
        ("Physics", "Mechanics", "Friction", 80, "stable", "Newton's Laws", 2, "improving"),
        ("Physics", "Thermodynamics", "Heat Transfer", 82, "stable", None, 1, "improving"),
        ("Mathematics", "Algebra", "Quadratic Equations", 78, "stable", "Factorization", 3, "improving"),
        ("Mathematics", "Algebra", "Factorization", 82, "stable", None, 2, "improving"),
        ("Mathematics", "Geometry", "Triangles", 60, "needs_work", "Angles", 2, "stable"),
        ("Mathematics", "Geometry", "Angles", 50, "needs_work", None, 2, "improving"),
        ("Mathematics", "Trigonometry", "Trig Ratios", 48, "needs_work", "Triangles", 1, "stable"),
    ]

    for topic, subtopic, concept, score, cls, prereq, freq, trend in attempt3_scores:
        cs = ConceptScore(
            test_attempt_id=attempt3.id,
            topic=topic,
            subtopic=subtopic,
            concept=concept,
            score=score,
            max_marks=10 * freq,
            marks_obtained=score / 100 * 10 * freq,
            frequency=freq,
            weighted_score=score * (0.7 + 0.3 * freq / 3),
            classification=cls,
            prerequisite_concept=prereq,
            is_root_cause=1 if prereq is None and cls in ("critical", "needs_work") else 0,
            trend=trend,
        )
        db.add(cs)

    # Add a revision plan for latest attempt
    plan = RevisionPlan(
        test_attempt_id=attempt3.id,
        plan_data=[
            {
                "day": 1,
                "concepts": ["Angles", "Triangles"],
                "activities": ["Review angle properties and theorems (30 min)", "Practice triangle congruence problems (30 min)", "Watch geometry visualization video (20 min)"],
                "time_allocation": "1.5 hours",
                "reasoning": "Angles is the root prerequisite for Triangles and Trig Ratios. Must fix this foundation first.",
            },
            {
                "day": 2,
                "concepts": ["Triangles", "Trig Ratios"],
                "activities": ["Complete triangle similarity worksheet (30 min)", "Introduction to trig ratios using triangles (30 min)", "Practice sin/cos/tan calculations (30 min)"],
                "time_allocation": "1.5 hours",
                "reasoning": "Building on Day 1's angle foundation to strengthen triangle understanding, then bridging to trigonometry.",
            },
            {
                "day": 3,
                "concepts": ["Trig Ratios", "Wave Properties"],
                "activities": ["Trig problem set with real-world applications (30 min)", "Review wave characteristics and formulas (30 min)", "Interactive wave simulation exercises (20 min)"],
                "time_allocation": "1.5 hours",
                "reasoning": "Consolidating trig (the weakest math area) while maintaining physics momentum on waves.",
            },
            {
                "day": 4,
                "concepts": ["Quadratic Equations", "Factorization"],
                "activities": ["Algebra refresher: factoring techniques (20 min)", "Solve 15 quadratic equations (40 min)", "Speed drill on mental factoring (20 min)"],
                "time_allocation": "1.5 hours",
                "reasoning": "Algebra scores dipped last month. Reinforcing the factorization → quadratic chain prevents future decline.",
            },
            {
                "day": 5,
                "concepts": ["Refraction", "Lens Formula"],
                "activities": ["Optics lab simulation (30 min)", "Lens formula derivation and practice (30 min)", "Solve 10 optics numericals (30 min)"],
                "time_allocation": "1.5 hours",
                "reasoning": "Physics optics is improving but not mastered yet. Targeted practice to push scores above 80.",
            },
            {
                "day": 6,
                "concepts": ["Review all weak areas"],
                "activities": ["Mixed problem set: geometry + trig (30 min)", "Physics conceptual MCQs (30 min)", "Timed mock test section (30 min)"],
                "time_allocation": "1.5 hours",
                "reasoning": "Cross-topic revision to identify any remaining gaps under test conditions.",
            },
            {
                "day": 7,
                "concepts": ["Full revision + self-assessment"],
                "activities": ["Complete practice test (45 min)", "Self-grade and identify remaining gaps (20 min)", "Create personal formula sheet (20 min)"],
                "time_allocation": "1.5 hours",
                "reasoning": "Final assessment day. The practice test simulates exam conditions to build confidence.",
            },
        ],
    )
    db.add(plan)

    db.commit()

    # Capture info before closing session
    student_name = student.name
    student_id = student.id

    db.close()
    print("✅ Demo data seeded successfully!")
    print(f"   Student: {student_name} (ID: {student_id})")
    print(f"   Attempts: 3 (Mid-Term → Unit Test 2 → Pre-Board)")
    print(f"   Score progression: 52% → 61% → 73%")


if __name__ == "__main__":
    seed()
