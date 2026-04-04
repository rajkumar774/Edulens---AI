"""
EduLens AI — CSV Parser Service
Parses test result CSVs into structured data
"""

import pandas as pd
import io
from typing import List, Dict, Any


def parse_csv(file_content: bytes) -> Dict[str, Any]:
    """
    Parse a CSV with columns:
    question_id, topic, subtopic, marks_obtained, max_marks, time_spent_seconds

    Returns structured dict with parsed questions and summary stats.
    Handles missing columns gracefully.
    """
    try:
        df = pd.read_csv(io.BytesIO(file_content))
    except Exception as e:
        raise ValueError(f"Failed to parse CSV: {str(e)}")

    # Normalize column names (lowercase, strip whitespace)
    df.columns = [col.strip().lower().replace(" ", "_") for col in df.columns]

    # Required columns (flexible matching)
    column_mapping = {
        "question_id": ["question_id", "qid", "q_id", "id", "question"],
        "topic": ["topic", "subject", "chapter"],
        "subtopic": ["subtopic", "sub_topic", "section", "concept"],
        "marks_obtained": ["marks_obtained", "marks", "score", "obtained"],
        "max_marks": ["max_marks", "total_marks", "maximum", "max"],
        "time_spent_seconds": ["time_spent_seconds", "time_spent", "time", "duration"],
    }

    resolved = {}
    for target, aliases in column_mapping.items():
        for alias in aliases:
            if alias in df.columns:
                resolved[target] = alias
                break

    # Require at least topic and marks
    if "topic" not in resolved:
        raise ValueError("CSV must contain a 'topic' column (or 'subject'/'chapter')")
    if "marks_obtained" not in resolved:
        raise ValueError("CSV must contain a 'marks_obtained' column (or 'marks'/'score')")
    if "max_marks" not in resolved:
        raise ValueError("CSV must contain a 'max_marks' column (or 'total_marks'/'max')")

    # Build question list
    questions: List[Dict[str, Any]] = []
    for idx, row in df.iterrows():
        q = {
            "question_id": str(row.get(resolved.get("question_id", ""), idx + 1)),
            "topic": str(row[resolved["topic"]]),
            "subtopic": str(row.get(resolved.get("subtopic", ""), "General")),
            "marks_obtained": float(row[resolved["marks_obtained"]]),
            "max_marks": float(row[resolved["max_marks"]]),
            "time_spent_seconds": int(row.get(resolved.get("time_spent_seconds", ""), 0)),
        }
        questions.append(q)

    # Summary statistics
    total_obtained = sum(q["marks_obtained"] for q in questions)
    total_max = sum(q["max_marks"] for q in questions)
    percentage = (total_obtained / total_max * 100) if total_max > 0 else 0

    # Topic-level aggregation
    topic_scores = {}
    for q in questions:
        topic = q["topic"]
        if topic not in topic_scores:
            topic_scores[topic] = {"obtained": 0, "max": 0, "count": 0}
        topic_scores[topic]["obtained"] += q["marks_obtained"]
        topic_scores[topic]["max"] += q["max_marks"]
        topic_scores[topic]["count"] += 1

    for topic in topic_scores:
        t = topic_scores[topic]
        t["percentage"] = round((t["obtained"] / t["max"] * 100) if t["max"] > 0 else 0, 1)

    return {
        "questions": questions,
        "total_questions": len(questions),
        "total_obtained": total_obtained,
        "total_max": total_max,
        "percentage": round(percentage, 1),
        "topic_scores": topic_scores,
    }
