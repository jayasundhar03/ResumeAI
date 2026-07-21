"""ATS compatibility scoring engine.

Combines two signals into a single 0-100 ATS score:
  1. Semantic similarity between resume and job description text, computed
     with a Sentence Transformers embedding model (cosine similarity).
  2. Skill overlap ratio: the fraction of required (JD) skills that are
     present in the resume.

The final score is a weighted blend, which tends to correlate better with
real-world ATS keyword matching than semantic similarity alone.
"""
from functools import lru_cache
from sklearn.metrics.pairwise import cosine_similarity

SEMANTIC_WEIGHT = 0.5
SKILL_WEIGHT = 0.5


@lru_cache(maxsize=1)
def _get_model():
    # Loaded lazily and cached so the (fairly large) model download/load
    # only happens once per process, not on every request.
    from sentence_transformers import SentenceTransformer
    return SentenceTransformer("all-MiniLM-L6-v2")


def semantic_similarity(resume_text: str, jd_text: str) -> float:
    """Cosine similarity between resume and JD embeddings, scaled to 0-1."""
    model = _get_model()
    embeddings = model.encode([resume_text, jd_text])
    sim = cosine_similarity([embeddings[0]], [embeddings[1]])[0][0]
    # Cosine similarity for sentence-transformers embeddings is typically
    # in [0, 1] for related text; clamp defensively.
    return max(0.0, min(1.0, float(sim)))


def skill_overlap_ratio(matched_skills: list, jd_skills: list) -> float:
    if not jd_skills:
        return 0.0
    return len(matched_skills) / len(jd_skills)


def compute_ats_score(resume_text: str, jd_text: str, matched_skills: list, jd_skills: list) -> float:
    sem = semantic_similarity(resume_text, jd_text)
    skill_ratio = skill_overlap_ratio(matched_skills, jd_skills)
    score = (SEMANTIC_WEIGHT * sem + SKILL_WEIGHT * skill_ratio) * 100
    return round(score, 2)
