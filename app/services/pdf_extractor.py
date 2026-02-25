"""Extract text from PDF using pypdf."""

from io import BytesIO

from pypdf import PdfReader


def extract_text_from_pdf(file_content: bytes) -> str:
    """
    Extract text from PDF bytes.
    Returns concatenated text from all pages; raises on invalid PDF.
    """
    reader = PdfReader(BytesIO(file_content))
    parts = []
    for page in reader.pages:
        text = page.extract_text()
        if text:
            parts.append(text)
    text = "\n".join(parts).strip()
    if not text:
        raise ValueError("No text could be extracted from the PDF")
    return text
