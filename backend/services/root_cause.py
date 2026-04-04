"""
EduLens AI — Root Cause Analyzer (Groq)
Identifies foundational gaps driving multiple weak areas using Llama via Groq.
"""

import os
import json
from groq import Groq
from typing import List, Dict, Any
from dotenv import load_dotenv

load_dotenv()

MODEL = "llama-3.3-70b-versatile"
client = Groq(api_key=os.getenv("GROQ_API_KEY", ""))


async def analyze_root_causes(mapped_concepts: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    """Identify which concepts are root causes (gaps that affect multiple other concepts)."""

    concept_summary = "\n".join([
        f"- {c.get('concept', c.get('topic', 'Unknown'))}: score={c.get('score', 0)}%, "
        f"prerequisite={c.get('prerequisite_concept', 'none')}"
        for c in mapped_concepts
    ])

    prompt = f"""You are an expert learning analytics AI. Analyze these weak concepts and their prerequisites to identify which ones are ROOT CAUSES — foundational gaps that are causing other concepts to be weak too.

Concepts:
{concept_summary}

A concept is a ROOT CAUSE if:
1. It is a prerequisite for other weak concepts, OR
2. It is a foundational concept with no prerequisite, AND it's critical

Return ONLY valid JSON (no markdown):
{{
    "root_causes": [
        {{
            "concept": "concept name",
            "topic": "topic name",
            "is_root_cause": true,
            "affects_concepts": ["other concept 1", "other concept 2"],
            "prerequisite_concept": "its prerequisite or null"
        }}
    ]
}}"""

    try:
        response = client.chat.completions.create(
            model=MODEL,
            messages=[{"role": "user", "content": prompt}],
            temperature=0.3,
            max_tokens=1500,
        )
        text = response.choices[0].message.content.strip()

        if "```json" in text:
            text = text.split("```json")[1].split("```")[0].strip()
        elif "```" in text:
            text = text.split("```")[1].split("```")[0].strip()

        data = json.loads(text)
        return data.get("root_causes", [])

    except Exception as e:
        raise ValueError(f"Root cause analysis failed: {str(e)}")
