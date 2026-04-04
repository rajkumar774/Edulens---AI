"""
EduLens AI — Concept Mapper (Groq)
Maps weak concepts to prerequisite gaps using Llama via Groq.
"""

import os
import json
from groq import Groq
from typing import List, Dict, Any
from dotenv import load_dotenv

load_dotenv()

MODEL = "llama-3.3-70b-versatile"
client = Groq(api_key=os.getenv("GROQ_API_KEY", ""))


async def map_concepts(weak_concepts: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    """For each weak concept, identify its prerequisite concept that may be the root cause."""

    concept_list = "\n".join([
        f"- {c.get('concept', c.get('topic', 'Unknown'))} (topic: {c.get('topic', 'General')}, score: {c.get('score', 0)}%)"
        for c in weak_concepts
    ])

    prompt = f"""You are an expert curriculum analyst. For each weak concept below, identify the most important prerequisite concept a student should have mastered first.

Weak concepts:
{concept_list}

Return ONLY valid JSON (no markdown):
{{
    "mappings": [
        {{
            "concept": "the weak concept name",
            "topic": "its topic",
            "prerequisite_concept": "the specific prerequisite concept name (or null if foundational)",
            "prerequisite_topic": "prerequisite topic",
            "why_prerequisite": "brief explanation"
        }}
    ]
}}"""

    try:
        response = client.chat.completions.create(
            model=MODEL,
            messages=[{"role": "user", "content": prompt}],
            temperature=0.3,
            max_tokens=2000,
        )
        text = response.choices[0].message.content.strip()

        if "```json" in text:
            text = text.split("```json")[1].split("```")[0].strip()
        elif "```" in text:
            text = text.split("```")[1].split("```")[0].strip()

        data = json.loads(text)
        mappings = data.get("mappings", [])

        # Merge back into original concept dicts
        mapping_lookup = {m["concept"]: m for m in mappings}
        result = []
        for c in weak_concepts:
            name = c.get("concept", c.get("topic", ""))
            m = mapping_lookup.get(name, {})
            result.append({
                **c,
                "prerequisite_concept": m.get("prerequisite_concept"),
                "prerequisite_topic": m.get("prerequisite_topic"),
            })
        return result

    except Exception as e:
        raise ValueError(f"Concept mapping failed: {str(e)}")


async def map_concepts_async(weak_concepts: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    return await map_concepts(weak_concepts)
