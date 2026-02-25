"""Summarization via Gemini API using EIT Assistant personality."""

import os

from google import genai

from app.utils.personality import get_system_prompt

GEMINI_API_KEY_ENV = "GEMINI_API_KEY"
# Optional: set GEMINI_MODEL_ID in .env (recommended: gemini-2.5-flash for deployment).
GEMINI_MODEL_ID_ENV = "GEMINI_MODEL_ID"
# Default: gemini-2.5-flash — set GEMINI_MODEL_ID=gemini-2.5-flash in .env so it works in all environments.
DEFAULT_MODEL_ID = "gemini-2.5-flash"


def _model_id() -> str:
    return (os.environ.get(GEMINI_MODEL_ID_ENV) or "").strip() or DEFAULT_MODEL_ID


def _get_client() -> genai.Client:
    """Create Gemini client; raises ValueError if API key missing."""
    api_key = os.environ.get(GEMINI_API_KEY_ENV)
    if not api_key or not api_key.strip():
        raise ValueError(f"Missing or empty environment variable: {GEMINI_API_KEY_ENV}")
    return genai.Client(api_key=api_key.strip())


def answer_question(question: str, context: str | None = None) -> str:
    """
    Answer a user question using the assistant identity and optional document context.
    If context is provided, answer based on that document/summary; otherwise answer
    about the assistant (e.g. who are you, present yourself).
    """
    if not question or not question.strip():
        raise ValueError("Question cannot be empty")
    client = _get_client()
    model_id = _model_id()
    system_prompt = get_system_prompt()
    if context and context.strip():
        prompt = (
            f"{system_prompt}\n\n"
            "Using ONLY the following document/summary, answer the user's question. "
            "If the answer is not in the document, say so.\n\n"
            f"Document:\n{context[:150000]}\n\n"
            f"Question: {question.strip()}"
        )
    else:
        prompt = (
            f"{system_prompt}\n\n"
            f"User asked: {question.strip()}\n\n"
            "Answer briefly. If they are asking who you are or to present yourself, use your identity above."
        )
    response = client.models.generate_content(model=model_id, contents=prompt)
    if not response or not response.text:
        raise ValueError("Empty response from model")
    return response.text.strip()


def summarize_text(text: str) -> str:
    """
    Summarize the given text using Gemini with EIT Assistant personality.
    Returns the summary string. Raises on API or config errors.
    """
    if not text or not text.strip():
        raise ValueError("Text to summarize cannot be empty")
    client = _get_client()
    model_id = _model_id()
    system_prompt = get_system_prompt()
    prompt = (
        f"{system_prompt}\n\n"
        "Summarize the following content in a professional, visionary, and concise way. "
        "Provide key insights and main points.\n\n"
        "Content:\n"
        f"{text[:100000]}"
    )
    response = client.models.generate_content(model=model_id, contents=prompt)
    if not response or not response.text:
        raise ValueError("Empty response from summarization model")
    return response.text.strip()
