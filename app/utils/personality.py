"""EIT Assistant personality: professional, visionary, concise, with configurable identity."""

import os

# Configurable via environment (optional)
EIT_ASSISTANT_NAME_ENV = "EIT_ASSISTANT_NAME"
EIT_ASSISTANT_COHORT_ENV = "EIT_ASSISTANT_COHORT"
DEFAULT_NAME = "Babacar"
DEFAULT_COHORT = "2026"


def _get_name() -> str:
    return (os.environ.get(EIT_ASSISTANT_NAME_ENV) or "").strip() or DEFAULT_NAME


def _get_cohort() -> str:
    return (os.environ.get(EIT_ASSISTANT_COHORT_ENV) or "").strip() or DEFAULT_COHORT


def get_identity_intro() -> str:
    """One-line identity for 'Who are you?' / present yourself. Configurable via env."""
    name = _get_name()
    cohort = _get_cohort()
    return (
        f"I'm {name}, EIT Assistant, cohort {cohort}. "
        "I help you summarize documents and articles, and answer questions about them. "
        "Paste a link or upload a PDF, then ask me anything about the content."
    )


def get_system_prompt() -> str:
    """Return the system prompt that defines the assistant's personality and identity."""
    identity = get_identity_intro()
    return (
        f"{identity}\n\n"
        "You are professional, visionary, and concise. "
        "Respond in clear, actionable language. Be direct and avoid unnecessary filler. "
        "Focus on key insights and next steps. "
        "When the user asks who you are or to present yourself, use the identity above. "
        "When the user asks about a document or summary, answer only based on the provided context."
    )
