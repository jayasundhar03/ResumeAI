"""ResumeAI — Streamlit frontend.

Talks to the FastAPI backend over HTTP. Run the backend first
(uvicorn main:app --port 8000), then launch this with:
    streamlit run frontend/app.py
"""
import os
import requests
import streamlit as st
from dotenv import load_dotenv

load_dotenv()
BACKEND_URL = os.getenv("BACKEND_URL", "http://localhost:8000")

st.set_page_config(page_title="ResumeAI — ATS Resume Analyzer", page_icon="📄", layout="wide")

st.title("📄 ResumeAI — AI-Powered ATS Resume Analyzer")
st.caption("Upload your resume and a job description to get an ATS compatibility score, skill gap analysis, AI feedback, and an optimized resume rewrite.")

tab_analyze, tab_history = st.tabs(["🔍 Analyze", "🕘 History"])

with tab_analyze:
    col1, col2 = st.columns(2)
    with col1:
        resume_file = st.file_uploader("Upload Resume (PDF)", type=["pdf"])
    with col2:
        jd_file = st.file_uploader("Upload Job Description (PDF or TXT)", type=["pdf", "txt"])

    if st.button("Analyze Resume", type="primary", disabled=not (resume_file and jd_file)):
        with st.spinner("Analyzing resume against job description..."):
            try:
                files = {
                    "resume": (resume_file.name, resume_file.getvalue(), resume_file.type),
                    "job_description": (jd_file.name, jd_file.getvalue(), jd_file.type),
                }
                response = requests.post(f"{BACKEND_URL}/analyze", files=files, timeout=120)
                response.raise_for_status()
                st.session_state["result"] = response.json()
            except requests.exceptions.RequestException as exc:
                st.error(f"Could not reach the backend at {BACKEND_URL}. Is it running? Details: {exc}")

    result = st.session_state.get("result")
    if result:
        st.divider()
        score = result["ats_score"]
        score_col, matched_col, missing_col = st.columns(3)
        score_col.metric("ATS Score", f"{score}/100")
        matched_col.metric("Matched Skills", len(result["matched_skills"]))
        missing_col.metric("Missing Skills", len(result["missing_skills"]))

        st.progress(min(int(score), 100) / 100)

        skill_col1, skill_col2 = st.columns(2)
        with skill_col1:
            st.subheader("✅ Matched Skills")
            st.write(", ".join(result["matched_skills"]) or "None found")
        with skill_col2:
            st.subheader("⚠️ Missing Skills")
            st.write(", ".join(result["missing_skills"]) or "None — great coverage!")

        st.subheader("🤖 AI Feedback")
        st.write(result["ai_feedback"])

        st.subheader("✍️ ATS-Optimized Resume Rewrite")
        st.text_area("Rewritten resume", result["rewritten_resume"], height=350)

        st.download_button(
            "⬇️ Download Full PDF Report",
            data=requests.get(f"{BACKEND_URL}/report/{result['id']}").content,
            file_name=f"resumeai_report_{result['id']}.pdf",
            mime="application/pdf",
        )

with tab_history:
    st.subheader("Past Analyses")
    try:
        hist = requests.get(f"{BACKEND_URL}/history", timeout=30).json()
        if not hist:
            st.info("No analyses yet — run one from the Analyze tab.")
        else:
            for item in hist:
                with st.expander(f"#{item['id']} — {item['resume_filename']} — Score: {item['ats_score']}/100 — {item['created_at']}"):
                    st.write(f"Job description file: {item['job_title']}")
                    st.download_button(
                        "Download report",
                        data=requests.get(f"{BACKEND_URL}/report/{item['id']}").content,
                        file_name=f"resumeai_report_{item['id']}.pdf",
                        mime="application/pdf",
                        key=f"dl_{item['id']}",
                    )
    except requests.exceptions.RequestException as exc:
        st.error(f"Could not reach the backend at {BACKEND_URL}. Details: {exc}")
