"""AI feedback generation and ATS resume rewriting via Google Gemini.

Falls back to deterministic, template-based output when no GEMINI_API_KEY
is configured, so the rest of the app remains fully functional (and
testable/demoable) without requiring an API key.
"""
import os
import google.generativeai as genai

_MODEL_NAME = "gemini-1.5-flash"


def _configured_model():
    api_key = os.getenv("GEMINI_API_KEY")
    if not api_key or api_key == "your_gemini_api_key_here":
        return None
    genai.configure(api_key=api_key)
    return genai.GenerativeModel(_MODEL_NAME)


def generate_feedback(resume_text: str, jd_text: str, matched_skills: list, missing_skills: list, ats_score: float) -> str:
    model = _configured_model()
    if model is None:
        return _fallback_feedback(matched_skills, missing_skills, ats_score)

    prompt = f"""You are an expert technical resume reviewer and ATS specialist.

Job description:
{jd_text[:4000]}

Candidate resume:
{resume_text[:4000]}

Matched skills: {', '.join(matched_skills) or 'None'}
Missing skills: {', '.join(missing_skills) or 'None'}
Computed ATS score: {ats_score}/100

Write concise, actionable feedback (150-250 words) covering:
1. Overall assessment of resume-to-job fit
2. The most important missing skills/keywords to add, and where
3. Specific wording or formatting changes to improve ATS parsing
4. Any quantifiable achievements the candidate should highlight more
"""
    try:
        response = model.generate_content(prompt)
        return response.text.strip()
    except Exception as exc:  # noqa: BLE001 - surface a usable fallback
        return _fallback_feedback(matched_skills, missing_skills, ats_score) + \
            f"\n\n(Note: AI service unavailable, showing rule-based feedback. Error: {exc})"


def rewrite_resume(resume_text: str, jd_text: str, missing_skills: list) -> str:
    model = _configured_model()
    if model is None:
        return _fallback_rewrite(resume_text, missing_skills)

    prompt = f"""You are an expert resume writer specializing in ATS optimization.

Rewrite the following resume so it better matches the job description below.
Keep all real experience and facts from the original resume — do not invent
new jobs, degrees, or achievements. Naturally incorporate these currently
missing keywords wherever the candidate's real experience supports them:
{', '.join(missing_skills) or 'None'}

Job description:
{jd_text[:4000]}

Original resume:
{resume_text[:6000]}

Return only the rewritten resume text, well-formatted with clear section headers.
"""
    try:
        response = model.generate_content(prompt)
        return response.text.strip()
    except Exception as exc:  # noqa: BLE001
        return _fallback_rewrite(resume_text, missing_skills) + \
            f"\n\n(Note: AI service unavailable, showing original resume with suggestions appended. Error: {exc})"


def _fallback_feedback(matched_skills, missing_skills, ats_score) -> str:
    lines = [
        f"Your resume currently scores {ats_score}/100 against this job description.",
    ]
    if matched_skills:
        lines.append(f"Strong matches found: {', '.join(matched_skills)}.")
    if missing_skills:
        lines.append(
            "To improve your ATS match, consider adding these keywords where "
            f"genuinely applicable to your experience: {', '.join(missing_skills)}."
        )
    else:
        lines.append("No major keyword gaps detected — good coverage of required skills.")
    lines.append(
        "General tips: use a simple single-column layout, standard section "
        "headings (Experience, Education, Skills), and quantify achievements "
        "with numbers/metrics where possible."
    )
    lines.append(
        "Note: this is rule-based fallback feedback. Add a GEMINI_API_KEY in "
        "your .env file to enable richer, AI-generated feedback."
    )
    return "\n".join(lines)


def _fallback_rewrite(resume_text: str, missing_skills: list) -> str:
    suggestion_block = ""
    if missing_skills:
        suggestion_block = (
            "\n\n--- Suggested Skills to Add (if applicable to your experience) ---\n"
            + ", ".join(missing_skills)
        )
    note = (
        "\n\n(Note: this is your original resume text with suggested keywords "
        "appended, since no GEMINI_API_KEY is configured. Add one in your .env "
        "file to get a fully AI-rewritten, ATS-optimized resume.)"
    )
    return resume_text + suggestion_block + note
