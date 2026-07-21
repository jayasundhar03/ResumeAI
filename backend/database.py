"""Database setup: SQLAlchemy engine, session, and ORM models."""
import os
import datetime
from sqlalchemy import create_engine, Column, Integer, String, Float, Text, DateTime
from sqlalchemy.orm import declarative_base, sessionmaker

DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///./resumeai.db")

engine = create_engine(
    DATABASE_URL, connect_args={"check_same_thread": False} if "sqlite" in DATABASE_URL else {}
)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()


class AnalysisRecord(Base):
    __tablename__ = "analysis_records"

    id = Column(Integer, primary_key=True, index=True)
    resume_filename = Column(String, nullable=True)
    job_title = Column(String, nullable=True)
    ats_score = Column(Float, nullable=False)
    matched_skills = Column(Text, nullable=False)   # JSON-encoded list
    missing_skills = Column(Text, nullable=False)   # JSON-encoded list
    ai_feedback = Column(Text, nullable=True)
    rewritten_resume = Column(Text, nullable=True)
    created_at = Column(DateTime, default=datetime.datetime.utcnow)


def init_db():
    Base.metadata.create_all(bind=engine)


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
