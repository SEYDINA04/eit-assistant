"""Middleware (trace ID injection)."""

from app.middleware.trace_id import TraceIDMiddleware

__all__ = ["TraceIDMiddleware"]
