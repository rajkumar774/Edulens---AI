"""
EduLens AI — Plan Router
Returns 7-day revision plan and resource recommendations
"""

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from database import get_db
from models import TestAttempt, ConceptScore, RevisionPlan, Resource, Student
from schemas import RevisionPlanResponse, RevisionPlanDay, ResourceResponse

router = APIRouter()


@router.get("/plan/{attempt_id}")
async def get_plan(attempt_id: int, db: Session = Depends(get_db)):
    """
    Get the revision plan for a test attempt.
    If no plan exists yet, generate one using AI.
    """
    attempt = db.query(TestAttempt).filter(TestAttempt.id == attempt_id).first()
    if not attempt:
        raise HTTPException(status_code=404, detail="Test attempt not found")

    student = db.query(Student).filter(Student.id == attempt.student_id).first()

    # Check for existing plan
    plan = db.query(RevisionPlan).filter(RevisionPlan.test_attempt_id == attempt_id).first()

    if not plan:
        # Generate plan using AI
        scores = db.query(ConceptScore).filter(
            ConceptScore.test_attempt_id == attempt_id
        ).all()

        weak_concepts = [
            {
                "topic": s.topic,
                "concept": s.concept or s.topic,
                "score": s.score,
                "classification": s.classification,
                "prerequisite_concept": s.prerequisite_concept,
            }
            for s in scores
            if s.classification in ("critical", "needs_work")
        ]

        if not weak_concepts:
            # No gaps — generate a maintenance plan
            weak_concepts = [
                {
                    "topic": s.topic,
                    "concept": s.concept or s.topic,
                    "score": s.score,
                    "classification": s.classification,
                    "prerequisite_concept": s.prerequisite_concept,
                }
                for s in scores
            ]

        try:
            from services.revision_planner import generate_revision_plan
            from services.resource_recommender import recommend_resources

            plan_data = await generate_revision_plan(weak_concepts)
            resources_data = await recommend_resources(weak_concepts)

            # Save plan to DB
            plan = RevisionPlan(
                test_attempt_id=attempt_id,
                plan_data=plan_data,
            )
            db.add(plan)

            # Save resources to DB
            for r in resources_data:
                resource = Resource(
                    concept=r["concept"],
                    title=r["title"],
                    resource_type=r["resource_type"],
                    url_search_term=r.get("url_search_term"),
                    estimated_time_minutes=r.get("estimated_time_minutes", 15),
                    why_this_helps=r.get("why_this_helps"),
                    urgency_rank=r.get("urgency_rank", 1),
                )
                db.add(resource)

            db.commit()
            db.refresh(plan)

        except Exception as e:
            # Fallback: generate a basic plan without AI
            plan_data = _generate_fallback_plan(weak_concepts)
            resources_data = []

            plan = RevisionPlan(
                test_attempt_id=attempt_id,
                plan_data=plan_data,
            )
            db.add(plan)
            db.commit()
            db.refresh(plan)

    # Get resources for this attempt's concepts
    scores = db.query(ConceptScore).filter(
        ConceptScore.test_attempt_id == attempt_id
    ).all()
    concept_names = [s.concept or s.topic for s in scores]
    resources = db.query(Resource).filter(Resource.concept.in_(concept_names)).all()

    # Build response
    plan_days = []
    if isinstance(plan.plan_data, list):
        for day_data in plan.plan_data:
            plan_days.append(RevisionPlanDay(
                day=day_data.get("day", 1),
                date=day_data.get("date"),
                concepts=day_data.get("concepts", []),
                activities=day_data.get("activities", []),
                time_allocation=day_data.get("time_allocation", "1-2 hours"),
                reasoning=day_data.get("reasoning", ""),
            ))

    resource_responses = [
        ResourceResponse(
            concept=r.concept,
            title=r.title,
            resource_type=r.resource_type,
            url_search_term=r.url_search_term,
            estimated_time_minutes=r.estimated_time_minutes,
            why_this_helps=r.why_this_helps,
            urgency_rank=r.urgency_rank,
        )
        for r in resources
    ]

    return RevisionPlanResponse(
        attempt_id=attempt_id,
        student_name=student.name if student else "Unknown",
        plan=plan_days,
        resources=resource_responses,
        created_at=plan.created_at,
    )


def _generate_fallback_plan(weak_concepts: list) -> list:
    """Generate a basic 7-day plan without AI when Gemini is unavailable."""
    # Sort by score (weakest first)
    sorted_concepts = sorted(weak_concepts, key=lambda x: x["score"])

    plan = []
    concepts_per_day = max(1, len(sorted_concepts) // 7 + 1)

    for day in range(1, 8):
        start = (day - 1) * concepts_per_day
        day_concepts = sorted_concepts[start:start + concepts_per_day]

        if not day_concepts:
            day_concepts = sorted_concepts[-1:]  # review hardest on remaining days

        plan.append({
            "day": day,
            "concepts": [c["concept"] for c in day_concepts],
            "activities": [
                f"Review fundamentals of {c['concept']}" for c in day_concepts
            ] + ["Practice problems", "Self-assessment quiz"],
            "time_allocation": "1.5-2 hours",
            "reasoning": f"Day {day}: Focus on {'weakest gaps' if day <= 3 else 'reinforcement and practice'}",
        })

    return plan
