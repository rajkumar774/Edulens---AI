"""
EduLens AI — Scoring Engine
Frequency-weighted concept scoring + weakness classification
"""

from typing import List, Dict, Any


def calculate_concept_scores(questions: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    """
    Score = (marks_obtained / max_marks) × 100 per concept.
    Weight by recurrence (topic appearing 3 times matters more).
    """
    # Aggregate by topic + subtopic
    concept_map: Dict[str, Dict[str, Any]] = {}

    for q in questions:
        key = f"{q['topic']}|{q.get('subtopic', 'General')}"
        if key not in concept_map:
            concept_map[key] = {
                "topic": q["topic"],
                "subtopic": q.get("subtopic", "General"),
                "concept": q.get("subtopic", q["topic"]),
                "marks_obtained": 0,
                "max_marks": 0,
                "frequency": 0,
                "time_spent": 0,
            }
        concept_map[key]["marks_obtained"] += q["marks_obtained"]
        concept_map[key]["max_marks"] += q["max_marks"]
        concept_map[key]["frequency"] += 1
        concept_map[key]["time_spent"] += q.get("time_spent_seconds", 0)

    # Calculate scores
    results = []
    max_frequency = max((c["frequency"] for c in concept_map.values()), default=1)

    for key, data in concept_map.items():
        raw_score = (data["marks_obtained"] / data["max_marks"] * 100) if data["max_marks"] > 0 else 0

        # Frequency weight: concepts appearing more often carry more weight
        freq_weight = data["frequency"] / max_frequency
        weighted_score = raw_score * (0.7 + 0.3 * freq_weight)

        classification = classify_weakness(weighted_score)

        results.append({
            "topic": data["topic"],
            "subtopic": data["subtopic"],
            "concept": data["concept"],
            "score": round(raw_score, 1),
            "max_marks": data["max_marks"],
            "marks_obtained": data["marks_obtained"],
            "frequency": data["frequency"],
            "weighted_score": round(weighted_score, 1),
            "classification": classification,
            "time_spent": data["time_spent"],
        })

    # Sort by weighted score (weakest first)
    results.sort(key=lambda x: x["weighted_score"])
    return results


def classify_weakness(score: float) -> str:
    """
    Classify score into weakness categories:
    0-40  = Critical gap (red)
    41-65 = Needs work (amber)
    66-85 = Stable (green)
    86-100 = Mastered (teal)
    """
    if score <= 40:
        return "critical"
    elif score <= 65:
        return "needs_work"
    elif score <= 85:
        return "stable"
    else:
        return "mastered"


def calculate_progress_delta(
    current_scores: List[Dict[str, Any]],
    previous_scores: List[Dict[str, Any]]
) -> Dict[str, Any]:
    """
    Compare current attempt vs previous.
    Returns improvement delta per concept + overall trend.
    """
    prev_map = {s["concept"]: s["weighted_score"] for s in previous_scores}

    deltas = []
    total_improvement = 0
    improving = 0
    declining = 0
    stable_count = 0

    for current in current_scores:
        concept = current["concept"]
        prev_score = prev_map.get(concept)

        if prev_score is not None:
            delta = current["weighted_score"] - prev_score
            total_improvement += delta

            if delta > 5:
                trend = "improving"
                improving += 1
            elif delta < -5:
                trend = "declining"
                declining += 1
            else:
                trend = "stable"
                stable_count += 1

            deltas.append({
                "concept": concept,
                "previous_score": prev_score,
                "current_score": current["weighted_score"],
                "delta": round(delta, 1),
                "trend": trend,
            })
        else:
            deltas.append({
                "concept": concept,
                "previous_score": None,
                "current_score": current["weighted_score"],
                "delta": None,
                "trend": "new",
            })

    # Overall trend
    if improving > declining:
        overall_trend = "improving"
    elif declining > improving:
        overall_trend = "declining"
    else:
        overall_trend = "stable"

    # Projected score (simple linear projection)
    avg_delta = total_improvement / len(deltas) if deltas else 0
    current_avg = sum(c["weighted_score"] for c in current_scores) / len(current_scores) if current_scores else 0
    projected = min(100, max(0, current_avg + avg_delta))

    return {
        "deltas": deltas,
        "overall_trend": overall_trend,
        "average_improvement": round(avg_delta, 1),
        "projected_next_score": round(projected, 1),
        "improving_count": improving,
        "declining_count": declining,
        "stable_count": stable_count,
    }
