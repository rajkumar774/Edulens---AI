<div align="center">

# 🌌 EduLens AI

### *See your knowledge galaxy. Find the gaps. Seal them before exam day.*

[![FastAPI](https://img.shields.io/badge/FastAPI-0.110-009688?logo=fastapi\&logoColor=white)](https://fastapi.tiangolo.com)
[![React](https://img.shields.io/badge/React-18-61DAFB?logo=react\&logoColor=black)](https://reactjs.org)
[![Groq](https://img.shields.io/badge/AI-Groq%20%7C%20LLaMA%203.3-orange?logo=meta\&logoColor=white)](https://console.groq.com)
[![TailwindCSS](https://img.shields.io/badge/Tailwind-v4-38BDF8?logo=tailwindcss\&logoColor=white)](https://tailwindcss.com)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

</div>

---

## � What is EduLens AI?

**EduLens AI** is an intelligent exam performance analysis platform. Upload your test results (CSV, PDF, or scanned image) and get:

- 🌌 **3D Knowledge Galaxy** — each concept is a star; brightness = mastery
- 🔍 **Root Cause Tracing** — pinpoints *why* you scored low, not just *where*
- 📅 **AI 7-Day Study Plan** — prerequisite-ordered revision schedule built by LLaMA 3.3 via Groq
- 📊 **Analytics Dashboard** — performance charts, concept breakdowns, trend analysis

---

## 🏗️ Architecture Overview

```
edulens-ai/
├── backend/                  # FastAPI (Python)
│   ├── main.py               # App entry point, CORS, routers
│   ├── database.py           # SQLAlchemy + SQLite setup
│   ├── models.py             # ORM models (Student, TestAttempt, ConceptScore, etc.)
│   ├── schemas.py            # Pydantic request/response schemas
│   ├── routers/
│   │   ├── upload.py         # POST /api/upload — file ingestion pipeline
│   │   ├── analysis.py       # GET /api/analysis/:id — concept breakdown
│   │   └── plan.py           # GET /api/plan/:id — 7-day study plan
│   └── services/
│       ├── csv_parser.py         # Flexible CSV column normalization
│       ├── scoring.py            # Frequency-weighted concept scoring
│       ├── revision_planner.py   # Groq LLaMA: 7-day plan generation
│       ├── concept_mapper.py     # Groq LLaMA: prerequisite mapping
│       ├── root_cause.py         # Groq LLaMA: root cause analysis
│       ├── resource_recommender.py # Groq LLaMA: resource suggestions
│       └── gemini_vision.py      # Groq Vision: PDF/image extraction
│
├── frontend/                 # React + Vite + Tailwind v4
│   └── src/
│       ├── pages/
│       │   ├── UploadPage.jsx    # Landing + file upload UI
│       │   └── Dashboard.jsx    # Galaxy, Analysis, Study Plan tabs
│       ├── services/
│       │   └── api.js           # Axios API client (auto-proxied to :8000)
│       └── index.css            # Global design system (glassmorphism)
│
└── docs/
    └── sample_test.csv       # Example CSV for testing
```

---

## 🚀 Getting Started

### Prerequisites

| Tool | Version |
|------|---------|
| Python | 3.11+ |
| Node.js | 18+ |
| Groq API Key | [Free at console.groq.com](https://console.groq.com/keys) |

---

### 1️⃣ Clone the Repository

```bash
git clone https://github.com/rajkumar774/Edulens---AI.git
cd Edulens---AI
```

---

### 2️⃣ Backend Setup

```bash
cd backend

# Create and activate virtual environment
python -m venv venv
venv\Scripts\activate          # Windows
# source venv/bin/activate     # macOS/Linux

# Install dependencies
pip install -r requirements.txt
```

#### Configure Environment

Create `backend/.env`:

```env
# Groq API Key (free — https://console.groq.com/keys)
GROQ_API_KEY=gsk_your_key_here

# Database (SQLite — no setup needed)
DATABASE_URL=sqlite:///./edulens.db

# Frontend URL for CORS
CORS_ORIGIN=http://localhost:5173
```

#### Start the Backend

```bash
uvicorn main:app --reload --port 8000
```

API docs available at → **http://localhost:8000/docs**

---

### 3️⃣ Frontend Setup

```bash
cd frontend
npm install
npm run dev
```

App runs at → **http://localhost:5173**

---

## 📂 CSV File Format

The simplest way to use EduLens is with a CSV file. Required columns:

| Column | Aliases Accepted | Description |
|--------|-----------------|-------------|
| `topic` | `subject`, `chapter` | Main concept area |
| `subtopic` | `sub_topic`, `section`, `concept` | Specific subtopic |
| `marks_obtained` | `marks`, `score`, `obtained` | Score achieved |
| `max_marks` | `total_marks`, `maximum`, `max` | Maximum possible marks |
| `question_id` | `qid`, `id`, `question` | *(optional)* Question identifier |
| `time_spent_seconds` | `time_spent`, `time`, `duration` | *(optional)* Time taken |

**Example:**

```csv
question_id,topic,subtopic,marks_obtained,max_marks,time_spent_seconds
1,Physics,Newton's Laws,8,10,120
2,Physics,Optics,3,10,200
3,Mathematics,Algebra,9,10,90
4,Mathematics,Geometry,4,10,180
5,Chemistry,Organic,6,10,150
```

Download the [sample CSV](docs/sample_test.csv) to test immediately.

---

## 🤖 AI Features

All AI features run on **Groq** (free tier, no credit card required):

| Feature | Model | Description |
|---------|-------|-------------|
| 7-Day Study Plan | `llama-3.3-70b-versatile` | Prerequisite-ordered revision schedule |
| Concept Mapping | `llama-3.3-70b-versatile` | Maps weak concepts to foundational gaps |
| Root Cause Analysis | `llama-3.3-70b-versatile` | Identifies the deepest knowledge gap |
| Resource Recommendations | `llama-3.3-70b-versatile` | Video + practice suggestions per concept |
| PDF/Image Extraction | `meta-llama/llama-4-scout-17b-16e-instruct` | Extracts Q&A from scanned answer sheets |

---

## 📊 Dashboard Tabs

### 🌌 Galaxy Tab
- Interactive 3D star visualization (Three.js + React Three Fiber)
- Each star = one concept; brightness = mastery level
- Red/pulsing stars = critical gaps
- Concept mastery bars below the galaxy

### 📊 Analysis Tab
- Score breakdown bar chart by topic
- Concept classification distribution (Mastered / Stable / Needs Work / Critical)
- Performance overview card

### 📅 Study Plan Tab
- 7-day revision plan in a responsive card grid
- Each day shows: concepts covered, activities, time allocation, AI reasoning
- Color-coded by priority (red = urgent, amber = moderate, green = maintenance)

---

## 🔌 API Reference

| Method | Endpoint | Description |
|--------|----------|-------------|
| `POST` | `/api/upload` | Upload test result file |
| `GET` | `/api/analysis/{student_id}` | Get concept analysis |
| `GET` | `/api/plan/{attempt_id}` | Get 7-day revision plan |
| `GET` | `/api/students` | List all students |
| `GET` | `/api/attempts/{student_id}` | List student's test attempts |
| `GET` | `/health` | Health check |
| `GET` | `/docs` | Interactive Swagger UI |

### Upload Request

```bash
curl -X POST http://localhost:8000/api/upload \
  -F "file=@your_test.csv" \
  -F "student_name=John Doe" \
  -F "test_name=Physics Mid-Term" \
  -F "subject=Physics"
```

### Upload Response

```json
{
  "upload_id": 1,
  "student_id": 1,
  "message": "Successfully processed 20 questions. Score: 73.0%",
  "questions_parsed": 20,
  "file_type": "csv"
}
```

---

## 🎨 Design System

EduLens uses a **"Galaxy"** dark glassmorphism design:

- **Background:** Multi-tone dark with ambient radial gradients
- **Cards:** `glass-card` — frosted glass with `backdrop-filter: blur(20px)` and subtle border
- **Typography:** `Outfit` (headings) + `Inter` (body) from Google Fonts
- **Colors:** Sky-400 (primary), Violet-500 (accent), Red-500 (critical), Teal-400 (mastered)
- **Animations:** Framer Motion for page transitions, scroll reveals, and stagger effects

---

## 🗄️ Database Schema

```
Student
  ├── id, name, email, grade, created_at
  └── → TestAttempt[]

TestAttempt
  ├── id, student_id, test_name, subject
  ├── total_marks, marks_obtained, percentage
  ├── upload_type (csv | pdf | image)
  ├── raw_data (JSON)
  └── → ConceptScore[], RevisionPlan

ConceptScore
  ├── id, test_attempt_id
  ├── topic, subtopic, concept
  ├── score, max_marks, marks_obtained
  ├── frequency, weighted_score
  ├── classification (critical | needs_work | stable | mastered)
  └── prerequisite_concept, is_root_cause

RevisionPlan
  └── id, test_attempt_id, plan_data (JSON), created_at
```

---

## �️ Tech Stack

| Layer | Technology |
|-------|-----------|
| Frontend | React 18, Vite, Tailwind CSS v4 |
| 3D Viz | Three.js, @react-three/fiber, @react-three/drei |
| Animation | Framer Motion |
| Backend | FastAPI, Python 3.11 |
| Database | SQLite (SQLAlchemy ORM) |
| AI | Groq API (LLaMA 3.3 70B + LLaMA 4 Scout Vision) |
| Charts | Recharts |

---

## 🤝 Contributing

1. Fork the repo
2. Create a feature branch: `git checkout -b feature/your-feature`
3. Commit your changes: `git commit -m 'feat: add your feature'`
4. Push: `git push origin feature/your-feature`
5. Open a Pull Request

---

## � License

MIT License — see [LICENSE](LICENSE) for details.

---

<div align="center">
Built with ❤️ by Rajkumar · Powered by <a href="https://console.groq.com">Groq</a>
</div>
