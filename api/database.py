"""Database setup: SQLAlchemy engine, session, and ORM models.

Supports any external PostgreSQL database (self-hosted, Neon, Supabase,
Railway, Aiven, etc.) via the DATABASE_URL environment variable.
Set DATABASE_URL in Vercel's Environment Variables dashboard.

The postgres:// scheme (common in many providers) is normalised to
postgresql:// which SQLAlchemy requires.

For local development, you can also use SQLite by setting:
  DATABASE_URL=sqlite:///./resumeai.db
"""
import os
import datetime
from sqlalchemy import create_engine, Column, Integer, String, Float, Text, DateTime
from sqlalchemy.orm import declarative_base, sessionmaker

_raw_url = os.getenv("DATABASE_URL", "sqlite:///./resumeai.db")

# Many Postgres providers emit `postgres://` which SQLAlchemy rejects — fix it.
if _raw_url.startswith("postgres://"):
    _raw_url = _raw_url.replace("postgres://", "postgresql://", 1)

DATABASE_URL = _raw_url
_is_sqlite = DATABASE_URL.startswith("sqlite")

engine = create_engine(
    DATABASE_URL,
    connect_args={"check_same_thread": False} if _is_sqlite else {},
    # Serverless-friendly pool: keep connections minimal since each Vercel
    # invocation is a short-lived process.
    pool_size=1 if not _is_sqlite else 5,
    max_overflow=0 if not _is_sqlite else 10,
    pool_pre_ping=True,   # detect stale connections before using them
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
