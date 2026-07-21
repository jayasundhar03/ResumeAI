"""Technical skill extraction and matching engine.

Uses a curated taxonomy of common technical skills/tools and matches them
against document text using word-boundary-aware, case-insensitive search.
This keeps the project dependency-light (no heavyweight NER model required)
while still giving solid, explainable results. The taxonomy can be extended
freely by adding entries to SKILL_TAXONOMY.
"""
import re
from typing import List, Set

SKILL_TAXONOMY = [
    # Languages
    "Python", "Java", "JavaScript", "TypeScript", "C++", "C#", "Go", "Rust",
    "Kotlin", "Swift", "PHP", "Ruby", "R", "Scala", "SQL", "HTML", "CSS",
    # Web frameworks
    "React", "Angular", "Vue", "Next.js", "Django", "Flask", "FastAPI",
    "Streamlit", "Spring Boot", "Express.js", "Node.js", "ASP.NET",
    # Data / ML
    "Machine Learning", "Deep Learning", "NLP", "Natural Language Processing",
    "Computer Vision", "Pandas", "NumPy", "Scikit-learn", "TensorFlow",
    "PyTorch", "Keras", "Sentence Transformers", "OpenCV", "Hugging Face",
    "LLM", "Large Language Models", "Prompt Engineering", "Data Analysis",
    "Data Visualization", "Power BI", "Tableau", "ETL",
    # Databases
    "MySQL", "PostgreSQL", "SQLite", "MongoDB", "Redis", "SQLAlchemy",
    "Oracle", "Firebase", "Elasticsearch",
    # Cloud / DevOps
    "AWS", "Azure", "Google Cloud", "GCP", "Docker", "Kubernetes", "CI/CD",
    "Jenkins", "Git", "GitHub", "GitLab", "Terraform", "Linux", "Nginx",
    # APIs / architecture
    "REST API", "GraphQL", "Microservices", "gRPC", "WebSockets",
    # Other tools
    "Jira", "Agile", "Scrum", "Excel", "PowerPoint", "Jupyter",
]

# Precompile regex patterns for word-boundary matching (handles multi-word
# skills like "Machine Learning" and symbol-containing ones like "C++").
_PATTERNS = {
    skill: re.compile(r"(?<![A-Za-z0-9])" + re.escape(skill) + r"(?![A-Za-z0-9])", re.IGNORECASE)
    for skill in SKILL_TAXONOMY
}


def extract_skills(text: str) -> List[str]:
    """Return the set of taxonomy skills found in the given text, preserving
    taxonomy casing, sorted alphabetically."""
    found: Set[str] = set()
    for skill, pattern in _PATTERNS.items():
        if pattern.search(text):
            found.add(skill)
    return sorted(found)


def match_skills(resume_skills: List[str], jd_skills: List[str]):
    """Compare resume skills against job-description skills.

    Returns (matched, missing) where `missing` are JD skills absent from
    the resume.
    """
    resume_set = {s.lower() for s in resume_skills}
    matched = [s for s in jd_skills if s.lower() in resume_set]
    missing = [s for s in jd_skills if s.lower() not in resume_set]
    return matched, missing
