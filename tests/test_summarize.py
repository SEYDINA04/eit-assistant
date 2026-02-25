"""Tests for summarization endpoints (mocked services)."""

import pytest
from unittest.mock import patch
from fastapi.testclient import TestClient


def test_summarize_url_validates_input(client: TestClient) -> None:
    """POST /api/summarize/url requires valid URL in body."""
    response = client.post("/api/summarize/url", json={})
    assert response.status_code == 422


def test_summarize_url_returns_summary_and_trace_id(client: TestClient) -> None:
    """POST /api/summarize/url returns summary and trace_id when extraction and summarization succeed."""
    with patch("app.api.routes.extract_article_text") as mock_extract:
        with patch("app.api.routes.summarize_text") as mock_summarize:
            mock_extract.return_value = "Article text here."
            mock_summarize.return_value = "Short summary."
            response = client.post(
                "/api/summarize/url",
                json={"url": "https://example.com/article"},
            )
    assert response.status_code == 200
    data = response.json()
    assert data["summary"] == "Short summary."
    assert "trace_id" in data
    assert response.headers.get("X-Trace-ID") == data["trace_id"]


def test_summarize_pdf_rejects_non_pdf(client: TestClient) -> None:
    """POST /api/summarize/pdf rejects file without .pdf extension."""
    response = client.post(
        "/api/summarize/pdf",
        files={"file": ("doc.txt", b"not a pdf", "text/plain")},
    )
    assert response.status_code == 422


def test_summarize_pdf_returns_summary_and_trace_id(client: TestClient) -> None:
    """POST /api/summarize/pdf returns summary and trace_id when extraction and summarization succeed."""
    # Minimal PDF-like bytes (PyPDF2 may still parse or fail; we mock extract)
    pdf_bytes = b"%PDF-1.4 dummy content"
    with patch("app.api.routes.extract_text_from_pdf") as mock_extract:
        with patch("app.api.routes.summarize_text") as mock_summarize:
            mock_extract.return_value = "PDF text content."
            mock_summarize.return_value = "PDF summary."
            response = client.post(
                "/api/summarize/pdf",
                files={"file": ("doc.pdf", pdf_bytes, "application/pdf")},
            )
    assert response.status_code == 200
    data = response.json()
    assert data["summary"] == "PDF summary."
    assert "trace_id" in data
    assert response.headers.get("X-Trace-ID") == data["trace_id"]
