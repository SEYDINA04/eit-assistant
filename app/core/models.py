"""Pydantic models for requests and responses."""

from pydantic import BaseModel, HttpUrl, Field


class UrlSummarizeRequest(BaseModel):
    """Request body for URL summarization."""

    url: HttpUrl = Field(..., description="Article URL to summarize")


class SummaryResponse(BaseModel):
    """Response model for summarization endpoints."""

    summary: str = Field(..., description="Generated summary")
    trace_id: str = Field(..., description="Request trace ID for debugging")
