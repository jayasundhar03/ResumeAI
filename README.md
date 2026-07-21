# ResumeAI – AI-Powered ATS Resume Analyzer

ResumeAI analyzes a resume against a job description and returns an ATS
(Applicant Tracking System) compatibility score, a skill gap analysis,
AI-generated feedback, an ATS-optimized resume rewrite, and a downloadable
PDF report.

## Architecture

- **Backend:** FastAPI (Python) — `backend/`
- **Frontend:** Streamlit — `frontend/`
- **Database:** SQLite via SQLAlchemy ORM
- **ML/NLP:** Sentence Transformers (`all-MiniLM-L6-v2`) for semantic
  similarity + a curated skill taxonomy for keyword matching
- **AI:** Google Gemini API for feedback generation and resume rewriting
  (falls back to rule-based output if no API key is configured)
- **PDF handling:** PyMuPDF (parsing) + ReportLab (report generation)

## Project Structure

```
resumeai/
├── backend/
│   ├── main.py                 # FastAPI app & routes
│   ├── database.py             # SQLAlchemy models & session
│   ├── models.py                # Pydantic schemas
│   └── services/
│       ├── pdf_parser.py        # PDF/TXT text extraction
│       ├── skill_extractor.py   # Skill taxonomy matching
│       ├── ats_scorer.py        # Semantic similarity + scoring
│       ├── ai_feedback.py       # Gemini feedback & rewrite
│       └── report_generator.py  # PDF report generation
├── frontend/
│   └── app.py                   # Streamlit UI
├── requirements.txt
├── Dockerfile.backend
├── Dockerfile.frontend
├── docker-compose.yml
└── .env.example
```

## Setup (local, without Docker)

1. **Create a virtual environment and install dependencies**
   ```bash
   python -m venv venv
   source venv/bin/activate      # Windows: venv\Scripts\activate
   pip install -r requirements.txt
   ```

2. **Configure environment variables**
   ```bash
   cp .env.example .env
   # Edit .env and add your GEMINI_API_KEY (optional — app works without it
   # using rule-based fallback feedback)
   ```

3. **Run the backend**
   ```bash
   cd backend
   uvicorn main:app --reload --port 8000
   ```
   API docs available at http://localhost:8000/docs

4. **Run the frontend** (in a separate terminal, from the project root)
   ```bash
   streamlit run frontend/app.py
   ```
   Open http://localhost:8501

## Setup with Docker

```bash
cp .env.example .env   # add your GEMINI_API_KEY
docker compose up --build
```
- Backend: http://localhost:8000
- Frontend: http://localhost:8501

## Notes

- The **first run** will download the `all-MiniLM-L6-v2` sentence-transformers
  model (~90MB); this requires internet access once, then it's cached locally.
- Without a `GEMINI_API_KEY`, the app still fully works — feedback and
  resume rewriting fall back to deterministic, rule-based logic instead of
  calling the LLM.
- The skill taxonomy in `backend/services/skill_extractor.py` is easy to
  extend — just add entries to the `SKILL_TAXONOMY` list.

## API Endpoints

| Method | Endpoint            | Description                              |
|--------|----------------------|-------------------------------------------|
| POST   | `/analyze`           | Upload resume + JD, run full analysis     |
| GET    | `/history`            | List past analyses                        |
| GET    | `/report/{id}`        | Download PDF report for a past analysis   |
| GET    | `/health`              | Health check                              |
