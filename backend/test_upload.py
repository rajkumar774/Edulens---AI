"""Quick test to hit /api/upload directly and surface the error."""
import httpx
import sys

CSV_PATH = r"d:\Projects\Edulens - AI\docs\sample_test.csv"

with open(CSV_PATH, "rb") as f:
    csv_content = f.read()

print(f"CSV size: {len(csv_content)} bytes")

with httpx.Client(timeout=30) as client:
    r = client.post(
        "http://localhost:8000/api/upload",
        data={
            "student_name": "Test Student",
            "test_name": "Test Exam",
            "subject": "Science",
        },
        files={"file": ("sample_test.csv", csv_content, "text/csv")},
    )
    print(f"Status: {r.status_code}")
    print(f"Body: {r.text}")
