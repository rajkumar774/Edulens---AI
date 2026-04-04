"""
EduLens AI — Progress Tracker
Tracks improvement deltas between test attempts
"""

from typing import List, Dict, Any, Optional
from sqlalchemy.orm import Session
from models import TestAttempt, ConceptScore


def calculate_and_store_delta(
    db: Session,
    current_attempt_id: int,
    student_id: int,
) -> Optional[Dict[str, Any]]:
    """
    Compare current attempt against the most recent previous attempt.
    Store delta in the TestAttempt model.
    """
    # Get current attempt's scores
    current_scores = db.query(ConceptScore).filter(
        ConceptScore.test_attempt_id == current_attempt_id
    ).all()

    # Get previous attempt
    previous_attempt = db.query(TestAttempt).filter(
        TestAttempt.student_id == student_id,
        TestAttempt.id != current_attempt_id,
    ).order_by(TestAttempt.created_at.desc()).first()

    if not previous_attempt:
        return None

    # Get previous scores
    previous_scores = db.query(ConceptScore).filter(
        ConceptScore.test_attempt_id == previous_attempt.id
    ).all()

    prev_map = {}
    for ps in previous_scores:
        key = ps.concept or ps.topic
        prev_map[key] = ps.weighted_score

    # Calculate deltas
    deltas = []
    for cs in current_scores:
        key = cs.concept or cs.topic
        prev_score = prev_map.get(key)

        if prev_score is not None:
            delta = cs.weighted_score - prev_score
            if delta > 5:
                trend = "improving"
            elif delta < -5:
                trend = "declining"
            else:
                trend = "stable"

            cs.trend = trend
            deltas.append({
                "concept": key,
                "previous": round(prev_score, 1),
                "current": round(cs.weighted_score, 1),
                "delta": round(delta, 1),
                "trend": trend,
            })

    # Store delta in attempt
    current_attempt = db.query(TestAttempt).filter(
        TestAttempt.id == current_attempt_id
    ).first()

    if current_attempt:
        current_attempt.improvement_delta = {
            "previous_attempt_id": previous_attempt.id,
            "deltas": deltas,
            "overall_percentage_change": round(
                current_attempt.percentage - previous_attempt.percentage, 1
            ),
        }

    db.commit()
    return current_attempt.improvement_delta
