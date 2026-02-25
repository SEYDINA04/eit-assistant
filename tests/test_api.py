"""Tests for API routes and middleware."""

import pytest
from fastapi.testclient import TestClient

from app.core.models import SummaryResponse, UrlSummarizeRequest


def test_health_returns_ok(client: TestClient) -> None:
    """GET /api/health returns status ok."""
    response = client.get("/api/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_root_returns_service_info(client: TestClient) -> None:
    """GET / returns service name and docs link."""
    response = client.get("/")
    assert response.status_code == 200
    data = response.json()
    assert data["service"] == "EIT Assistant"
    assert "docs" in data


def test_trace_id_header_present(client: TestClient) -> None:
    """Responses include X-Trace-ID header."""
    response = client.get("/api/health")
    assert response.status_code == 200
    assert "X-Trace-ID" in response.headers
    trace_id = response.headers["X-Trace-ID"]
    assert len(trace_id) == 36  # UUID string length
    assert trace_id.count("-") == 4


def test_summary_response_model() -> None:
    """SummaryResponse serializes correctly."""
    resp = SummaryResponse(summary="Test summary", trace_id="trace-123")
    assert resp.summary == "Test summary"
    assert resp.trace_id == "trace-123"


def test_url_summarize_request_validates_url() -> None:
    """UrlSummarizeRequest accepts valid HttpUrl."""
    req = UrlSummarizeRequest(url="https://example.com/article")
    assert str(req.url) == "https://example.com/article"
