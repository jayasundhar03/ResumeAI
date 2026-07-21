"""ResumeAI backend — FastAPI application.

Endpoints:
  POST /analyze         Upload resume + job description, run full analysis
  GET  /history          List past analyses
  GET  /report/{id}      Download the PDF report for a past analysis
  GET  /health            Health check
"""
import json
import io
import os
from dotenv import load_dotenv
load_dotenv()

from fastapi import FastAPI, UploadFile, File, HTTPException, Depends
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import StreamingResponse
from sqlalchemy.orm import Session
from typing import List

from database import init_db, get_db, AnalysisRecord
from models import AnalysisResponse, HistoryItem
from services import pdf_parser, skill_extractor, ats_scorer, ai_feedback, report_generator

app = FastAPI(title="ResumeAI", description="AI-Powered ATS Resume Analyzer", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.on_event("startup")
def on_startup():
    init_db()


@app.get("/health")
def health():
    return {"status": "ok"}


@app.post("/analyze", response_model=AnalysisResponse)
async def analyze(
    resume: UploadFile = File(...),
    job_description: UploadFile = File(...),
    db: Session = Depends(get_db),
):
    resume_bytes = await resume.read()
    jd_bytes = await job_description.read()

    try:
        resume_text = pdf_parser.extract_text(resume.filename, resume_bytes)
        jd_text = pdf_parser.extract_text(job_description.filename, jd_bytes)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc))

    if not resume_text.strip() or not jd_text.strip():
        raise HTTPException(status_code=400, detail="Could not extract text from one of the uploaded files.")

    resume_skills = skill_extractor.extract_skills(resume_text)
    jd_skills = skill_extractor.extract_skills(jd_text)
    matched_skills, missing_skills = skill_extractor.match_skills(resume_skills, jd_skills)

    ats_score = ats_scorer.compute_ats_score(resume_text, jd_text, matched_skills, jd_skills)

    feedback = ai_feedback.generate_feedback(resume_text, jd_text, matched_skills, missing_skills, ats_score)
    rewritten = ai_feedback.rewrite_resume(resume_text, jd_text, missing_skills)

    record = AnalysisRecord(
        resume_filename=resume.filename,
        job_title=job_description.filename,
        ats_score=ats_score,
        matched_skills=json.dumps(matched_skills),
        missing_skills=json.dumps(missing_skills),
        ai_feedback=feedback,
        rewritten_resume=rewritten,
    )
    db.add(record)
    db.commit()
    db.refresh(record)

    return AnalysisResponse(
        id=record.id,
        ats_score=ats_score,
        matched_skills=matched_skills,
        missing_skills=missing_skills,
        ai_feedback=feedback,
        rewritten_resume=rewritten,
    )


@app.get("/history", response_model=List[HistoryItem])
def history(db: Session = Depends(get_db)):
    records = db.query(AnalysisRecord).order_by(AnalysisRecord.created_at.desc()).all()
    return records


@app.get("/report/{record_id}")
def download_report(record_id: int, db: Session = Depends(get_db)):
    record = db.query(AnalysisRecord).filter(AnalysisRecord.id == record_id).first()
    if not record:
        raise HTTPException(status_code=404, detail="Analysis record not found.")

    pdf_bytes = report_generator.generate_pdf_report(
        resume_filename=record.resume_filename,
        ats_score=record.ats_score,
        matched_skills=json.loads(record.matched_skills),
        missing_skills=json.loads(record.missing_skills),
        ai_feedback=record.ai_feedback or "",
        rewritten_resume=record.rewritten_resume or "",
    )
    return StreamingResponse(
        io.BytesIO(pdf_bytes),
        media_type="application/pdf",
        headers={"Content-Disposition": f"attachment; filename=resumeai_report_{record_id}.pdf"},
    )


if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)
