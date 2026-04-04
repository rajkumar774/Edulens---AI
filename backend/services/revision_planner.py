"""
EduLens AI — Revision Planner (Groq)
Generates a 7-day study plan from weak concepts using Llama via Groq.
"""

import os
import json
from groq import Groq
from typing import List, Dict, Any
from dotenv import load_dotenv

load_dotenv()

MODEL = "llama-3.3-70b-versatile"
client = Groq(api_key=os.getenv("GROQ_API_KEY", ""))


async def generate_revision_plan(weak_concepts: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    """Generate a 7-day revision plan sorted by prerequisite order."""

    concept_summary = "\n".join([
        f"- {c.get('concept', c.get('topic', 'Unknown'))}: score={c.get('score', 0)}%, "
        f"classification={c.get('classification', 'unknown')}, "
        f"prerequisite={c.get('prerequisite_concept', 'none')}"
        for c in weak_concepts
    ])

    prompt = f"""You are an expert study coach. Create a 7-day study revision plan for a student with these weak concepts:

{concept_summary}

Rules:
1. Fix prerequisite concepts first (prerequisite order)
2. Critical gaps get days 1-2, needs_work get days 3-5, stable get days 6-7
3. Each day: 1.5-2 hours max
4. Be very specific with activities

Return ONLY valid JSON (no markdown, no explanation):
{{
    "plan": [
        {{
            "day": 1,
            "concepts": ["concept1", "concept2"],
            "activities": ["30 min: activity description", "30 min: activity description"],
            "time_allocation": "1.5 hours",
            "reasoning": "Why these concepts on this day"
        }}
    ]
}}"""

    try:
        response = client.chat.completions.create(
            model=MODEL,
            messages=[{"role": "user", "content": prompt}],
            temperature=0.4,
            max_tokens=3000,
        )
        text = response.choices[0].message.content.strip()

        # Strip markdown code fences if present
        if "```json" in text:
            text = text.split("```json")[1].split("```")[0].strip()
        elif "```" in text:
            text = text.split("```")[1].split("```")[0].strip()

        data = json.loads(text)
        return data.get("plan", [])

    except Exception as e:
        raise ValueError(f"Revision plan generation failed: {str(e)}")
