"""Generates a downloadable PDF analysis report using ReportLab."""
import io
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import cm
from reportlab.lib import colors
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
)


def generate_pdf_report(
    resume_filename: str,
    ats_score: float,
    matched_skills: list,
    missing_skills: list,
    ai_feedback: str,
    rewritten_resume: str,
) -> bytes:
    buffer = io.BytesIO()
    doc = SimpleDocTemplate(
        buffer, pagesize=A4,
        topMargin=2 * cm, bottomMargin=2 * cm, leftMargin=2 * cm, rightMargin=2 * cm,
    )
    styles = getSampleStyleSheet()
    title_style = ParagraphStyle("TitleStyle", parent=styles["Title"], textColor=colors.HexColor("#1F2A44"))
    heading_style = ParagraphStyle("HeadingStyle", parent=styles["Heading2"], textColor=colors.HexColor("#2E4372"), spaceBefore=14)
    body_style = ParagraphStyle("BodyStyle", parent=styles["BodyText"], leading=15)

    story = []
    story.append(Paragraph("ResumeAI — ATS Analysis Report", title_style))
    story.append(Paragraph(f"Resume file: {resume_filename or 'N/A'}", body_style))
    story.append(Spacer(1, 12))

    score_table = Table(
        [["ATS Compatibility Score", f"{ats_score} / 100"]],
        colWidths=[9 * cm, 6 * cm],
    )
    score_table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), colors.HexColor("#EEF2FB")),
        ("TEXTCOLOR", (0, 0), (-1, -1), colors.HexColor("#1F2A44")),
        ("FONTSIZE", (0, 0), (-1, -1), 12),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 8),
        ("TOPPADDING", (0, 0), (-1, -1), 8),
        ("GRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#C6D0E8")),
    ]))
    story.append(score_table)

    story.append(Paragraph("Matched Skills", heading_style))
    story.append(Paragraph(", ".join(matched_skills) if matched_skills else "None found", body_style))

    story.append(Paragraph("Missing Skills", heading_style))
    story.append(Paragraph(", ".join(missing_skills) if missing_skills else "None — great coverage!", body_style))

    story.append(Paragraph("AI Feedback", heading_style))
    for para in ai_feedback.split("\n"):
        if para.strip():
            story.append(Paragraph(para.strip(), body_style))

    story.append(Paragraph("ATS-Optimized Resume Rewrite", heading_style))
    for para in rewritten_resume.split("\n"):
        if para.strip():
            story.append(Paragraph(para.strip(), body_style))

    doc.build(story)
    buffer.seek(0)
    return buffer.read()
