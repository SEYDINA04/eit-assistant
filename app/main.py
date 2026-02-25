"""EIT Assistant – FastAPI application entry point."""

from contextlib import asynccontextmanager

from dotenv import load_dotenv

from fastapi import FastAPI

# Load .env so GEMINI_API_KEY and other vars are available
load_dotenv()
from fastapi.responses import JSONResponse

from app.api.routes import router
from app.middleware.trace_id import TraceIDMiddleware
from app.utils.logger import get_logger

logger = get_logger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Startup and shutdown lifecycle."""
    logger.info("EIT Assistant starting")
    yield
    logger.info("EIT Assistant shutting down")


app = FastAPI(
    title="EIT Assistant",
    description="Production-ready AI Assistant for URL and PDF summarization.",
    lifespan=lifespan,
)

app.add_middleware(TraceIDMiddleware)
app.include_router(router, prefix="/api", tags=["api"])


@app.get("/")
async def root():
    """Root endpoint."""
    return {"service": "EIT Assistant", "docs": "/docs"}


@app.exception_handler(Exception)
async def global_exception_handler(request, exc: Exception):
    """Return HTTP 500 on internal errors."""
    trace_id = getattr(request.state, "trace_id", None)
    logger.exception(
        "Unhandled exception: %s",
        exc,
        extra={"trace_id": trace_id},
    )
    return JSONResponse(
        status_code=500,
        content={
            "detail": "An internal error occurred.",
            "trace_id": trace_id,
        },
        headers={"X-Trace-ID": trace_id} if trace_id else {},
    )
