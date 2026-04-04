"""
EduLens AI — Resource Recommender (Groq)
Recommends learning resources for weak concepts using Llama via Groq.
"""

import os
import json
from groq import Groq
from typing import List, Dict, Any
from dotenv import load_dotenv

load_dotenv()

MODEL = "llama-3.3-70b-versatile"
client = Groq(api_key=os.getenv("GROQ_API_KEY", ""))


async def recommend_resources(weak_concepts: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    """Generate learning resource recommendations for each weak concept."""

    # Only top 5 weakest to stay within token limits
    top_weak = sorted(weak_concepts, key=lambda x: x.get("score", 100))[:5]

    concept_list = "\n".join([
        f"- {c.get('concept', c.get('topic', 'Unknown'))} (score: {c.get('score', 0)}%, topic: {c.get('topic', 'General')})"
        for c in top_weak
    ])

    prompt = f"""You are a study resource curator. Recommend 2 learning resources for each of these weak concepts.

Weak concepts:
{concept_list}

For each concept, recommend one video and one practice resource.

Return ONLY valid JSON (no markdown):
{{
    "resources": [
        {{
            "concept": "concept name",
            "title": "Specific resource/video title",
            "resource_type": "video",
            "why_this_helps": "brief explanation",
            "estimated_time_minutes": 20
        }},
        {{
            "concept": "concept name",
            "title": "Practice set or worksheet title",
            "resource_type": "practice",
            "why_this_helps": "brief explanation",
            "estimated_time_minutes": 30
        }}
    ]
}}"""

    try:
        response = client.chat.completions.create(
            model=MODEL,
            messages=[{"role": "user", "content": prompt}],
            temperature=0.4,
            max_tokens=2000,
        )
        text = response.choices[0].message.content.strip()

        if "```json" in text:
            text = text.split("```json")[1].split("```")[0].strip()
        elif "```" in text:
            text = text.split("```")[1].split("```")[0].strip()

        data = json.loads(text)
        return data.get("resources", [])

    except Exception as e:
        raise ValueError(f"Resource recommendation failed: {str(e)}")
