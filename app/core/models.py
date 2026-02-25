"""Pydantic models for requests and responses."""

from pydantic import BaseModel, HttpUrl, Field


class UrlSummarizeRequest(BaseModel):
    """Request body for URL summarization."""

    url: HttpUrl = Field(..., description="Article URL to summarize")


class SummaryResponse(BaseModel):
    """Response model for summarization endpoints."""

    summary: str = Field(..., description="Generated summary")
    trace_id: str = Field(..., description="Request trace ID for debugging")


class AskRequest(BaseModel):
    """Request body for asking a question about a document or the assistant."""

    question: str = Field(..., min_length=1, description="User question")
    context: str | None = Field(
        default=None,
        description="Optional document/summary text to answer from; if omitted, answer about the assistant (e.g. who are you).",
    )


class AskResponse(BaseModel):
    """Response model for /api/ask."""

    answer: str = Field(..., description="Assistant answer")
    trace_id: str = Field(..., description="Request trace ID for debugging")
