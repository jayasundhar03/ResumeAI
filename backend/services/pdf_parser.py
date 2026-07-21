"""Text extraction from uploaded PDF/TXT resume and job description files."""
import io
import re
import fitz  # PyMuPDF


def extract_text_from_pdf(file_bytes: bytes) -> str:
    """Extract raw text from a PDF given its bytes."""
    text_parts = []
    with fitz.open(stream=file_bytes, filetype="pdf") as doc:
        for page in doc:
            text_parts.append(page.get_text())
    return "\n".join(text_parts)


def extract_text(filename: str, file_bytes: bytes) -> str:
    """Dispatch extraction based on file extension. Supports .pdf and .txt."""
    lower = filename.lower()
    if lower.endswith(".pdf"):
        raw = extract_text_from_pdf(file_bytes)
    elif lower.endswith(".txt"):
        raw = file_bytes.decode("utf-8", errors="ignore")
    else:
        raise ValueError("Unsupported file type. Please upload a .pdf or .txt file.")
    return clean_text(raw)


def clean_text(text: str) -> str:
    """Basic NLP cleanup: collapse whitespace, strip odd control characters."""
    text = re.sub(r"[ \t]+", " ", text)
    text = re.sub(r"\n{2,}", "\n", text)
    return text.strip()
