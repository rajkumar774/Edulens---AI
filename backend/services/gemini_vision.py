"""
EduLens AI — Vision Service (Groq)
Extracts questions/answers from PDFs and images using Groq's models.
"""

import os
import base64
import json
import io
import re
from groq import Groq
from typing import Dict, Any, List
from PIL import Image
from PyPDF2 import PdfReader
from dotenv import load_dotenv

load_dotenv()

VISION_MODEL = "meta-llama/llama-4-scout-17b-16e-instruct"
TEXT_MODEL = "llama-3.3-70b-versatile"
client = Groq(api_key=os.getenv("GROQ_API_KEY", ""))


async def extract_from_image(image_bytes: bytes) -> Dict[str, Any]:
    """Send image as base64 to Groq Vision model and extract question data."""
    try:
        img = Image.open(io.BytesIO(image_bytes))
        buf = io.BytesIO()
        img.save(buf, format="JPEG")
        b64 = base64.b64encode(buf.getvalue()).decode("utf-8")

        prompt = """Extract all exam questions and student answers from this image.
Return ONLY valid JSON, nothing else:
{"questions": [{"question_id": "1", "question": "...", "student_answer": "...", "topic": "...", "subtopic": "...", "is_correct": true, "marks_obtained": 2, "max_marks": 2}]}"""

        response = client.chat.completions.create(
            model=VISION_MODEL,
            messages=[{
                "role": "user",
                "content": [
                    {"type": "text", "text": prompt},
                    {"type": "image_url", "image_url": {"url": f"data:image/jpeg;base64,{b64}"}},
                ],
            }],
            temperature=0.0,
            max_tokens=8192,
        )

        text = response.choices[0].message.content.strip()
        return _parse_and_total(text)

    except Exception as e:
        raise ValueError(f"Groq Vision extraction failed: {str(e)}")


async def extract_from_pdf(pdf_bytes: bytes) -> Dict[str, Any]:
    """Extract text from PDF, then use Groq text model to parse structure."""
    try:
        reader = PdfReader(io.BytesIO(pdf_bytes))
        all_text = ""
        for page in reader.pages:
            t = page.extract_text()
            if t:
                all_text += t + "\n\n"

        if all_text.strip():
            return await _extract_from_text(all_text)
        else:
            return await extract_from_image(pdf_bytes)

    except Exception as e:
        raise ValueError(f"PDF extraction failed: {str(e)}")


async def _extract_from_text(text: str) -> Dict[str, Any]:
    """Use Groq text model to parse extracted text into structured questions."""
    try:
        capped = text[:5000]

        prompt = f"""You are a JSON API. Extract questions from this exam text.
Output ONLY valid JSON — no explanation, no markdown, no extra text.

JSON format:
{{"questions": [{{"question_id": "1", "question": "text", "student_answer": "text", "topic": "topic", "subtopic": "subtopic", "is_correct": true, "marks_obtained": 2, "max_marks": 2}}]}}

EXAM TEXT:
{capped}"""

        response = client.chat.completions.create(
            model=TEXT_MODEL,
            messages=[
                {"role": "system", "content": "You output only valid JSON. Never add explanations or markdown."},
                {"role": "user", "content": prompt},
            ],
            temperature=0.0,
            max_tokens=8192,
        )

        raw = response.choices[0].message.content.strip()
        return _parse_and_total(raw)

    except Exception as e:
        raise ValueError(f"Text extraction failed: {str(e)}")


def _parse_and_total(text: str) -> Dict[str, Any]:
    """Parse JSON response with multi-strategy repair for truncated output."""
    # Strip markdown fences
    if "```json" in text:
        text = text.split("```json")[1].split("```")[0].strip()
    elif "```" in text:
        text = text.split("```")[1].split("```")[0].strip()
    text = text.strip()

    # Strategy 1: direct parse
    try:
        return _total_from_data(json.loads(text))
    except json.JSONDecodeError:
        pass

    # Strategy 2: repair truncated JSON by appending closing brackets
    for suffix in ["\n]}", "]}", "\n  ]\n}", "  ]\n}"]:
        try:
            return _total_from_data(json.loads(text + suffix))
        except (json.JSONDecodeError, Exception):
            pass

    # Strategy 3: extract all complete question objects via regex and rebuild
    pattern = re.compile(
        r'\{\s*"question_id"\s*:[\s\S]*?"max_marks"\s*:\s*[\d.]+\s*\}',
        re.DOTALL
    )
    matches = pattern.findall(text)
    if matches:
        try:
            questions = []
            for m in matches:
                try:
                    questions.append(json.loads(m))
                except Exception:
                    pass
            if questions:
                return _total_from_data({"questions": questions})
        except Exception:
            pass

    raise ValueError(
        f"Could not parse model response as JSON. Raw response (first 200 chars): {text[:200]}"
    )


def _total_from_data(data: Dict[str, Any]) -> Dict[str, Any]:
    """Compute summary totals from a parsed questions dict."""
    questions = data.get("questions", [])
    total_obtained = sum(float(q.get("marks_obtained", 0)) for q in questions)
    total_max = sum(float(q.get("max_marks", 0)) for q in questions)
    return {
        "questions": questions,
        "total_questions": len(questions),
        "total_obtained": total_obtained,
        "total_max": total_max,
        "percentage": round((total_obtained / total_max * 100) if total_max > 0 else 0, 1),
        "topic_scores": _aggregate_topics(questions),
    }


def _aggregate_topics(questions: list) -> dict:
    """Aggregate questions by topic for summary stats."""
    topics: Dict[str, Any] = {}
    for q in questions:
        topic = q.get("topic", "General")
        if topic not in topics:
            topics[topic] = {"obtained": 0, "max": 0, "count": 0}
        topics[topic]["obtained"] += float(q.get("marks_obtained", 0))
        topics[topic]["max"] += float(q.get("max_marks", 0))
        topics[topic]["count"] += 1

    for topic in topics:
        t = topics[topic]
        t["percentage"] = round((t["obtained"] / t["max"] * 100) if t["max"] > 0 else 0, 1)

    return topics
