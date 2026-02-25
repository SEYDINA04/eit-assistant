"""FastAPI route definitions."""

import httpx
from fastapi import APIRouter, Request, UploadFile, HTTPException
from fastapi.responses import JSONResponse

from pypdf.errors import PyPdfError

from app.core.models import AskRequest, AskResponse, SummaryResponse, UrlSummarizeRequest
from app.services.summarize_service import answer_question, summarize_text
from app.services.url_extractor import extract_article_text
from app.services.pdf_extractor import extract_text_from_pdf
from app.utils.logger import get_logger

router = APIRouter()
logger = get_logger(__name__)

PDF_CONTENT_TYPE = "application/pdf"
PDF_EXTENSION = ".pdf"
MAX_PDF_SIZE_MB = 20
MAX_PDF_BYTES = MAX_PDF_SIZE_MB * 1024 * 1024


def _raise_summarize_error(trace_id: str) -> None:
    """Raise HTTPException for summarization failures (e.g. Gemini API errors)."""
    raise HTTPException(
        status_code=502,
        detail="Summarization service error. Check that GEMINI_API_KEY is set and the model is available.",
    )


@router.get("/health")
async def health():
    """Health check for deployment and load balancers."""
    return {"status": "ok"}


def _trace_id(request: Request) -> str:
    return getattr(request.state, "trace_id", "")


@router.post("/summarize/url", response_model=SummaryResponse)
async def summarize_url(request: Request, body: UrlSummarizeRequest):
    """
    Summarize an article from a URL, or a PDF if the URL points to a PDF.
    For PDF URLs: downloads and extracts text with pypdf, then summarizes.
    For HTML: extracts with newspaper3k (and fallback), then summarizes.
    """
    trace_id = _trace_id(request)
    url_str = str(body.url).strip()
    logger.info("Summarizing URL", extra={"trace_id": trace_id, "url": url_str})

    def _summarize(text: str):
        summary = summarize_text(text)
        return SummaryResponse(summary=summary, trace_id=trace_id)

    # PDF URL: download and run through PDF pipeline
    if url_str.lower().endswith(PDF_EXTENSION):
        try:
            async with httpx.AsyncClient(follow_redirects=True, timeout=30) as client:
                response = await client.get(url_str)
                response.raise_for_status()
            content = response.content
            if response.headers.get("content-type", "").lower().split(";")[0].strip() != PDF_CONTENT_TYPE:
                # Some servers don't set Content-Type; still try if extension was .pdf
                pass
            if len(content) > MAX_PDF_BYTES:
                raise HTTPException(
                    status_code=422,
                    detail=f"PDF from URL must be smaller than {MAX_PDF_SIZE_MB} MB",
                )
            if len(content) == 0:
                raise HTTPException(status_code=422, detail="PDF from URL is empty")
            text = extract_text_from_pdf(content)
            return _summarize(text)
        except httpx.HTTPStatusError as e:
            logger.warning("Failed to fetch PDF URL: %s", e, extra={"trace_id": trace_id})
            raise HTTPException(status_code=422, detail=f"Cannot fetch PDF from URL: {e.response.status_code}")
        except PyPdfError as e:
            logger.warning("PDF from URL read error: %s", e, extra={"trace_id": trace_id})
            raise HTTPException(status_code=422, detail=f"Invalid or unreadable PDF from URL: {e!s}")
        except ValueError as e:
            logger.warning("URL (PDF) summarization validation error: %s", e, extra={"trace_id": trace_id})
            raise HTTPException(status_code=422, detail=str(e))
        except Exception:
            logger.exception("URL (PDF) summarization failed", extra={"trace_id": trace_id})
            _raise_summarize_error(trace_id)

    # HTML / article URL
    try:
        text = extract_article_text(url_str)
        return _summarize(text)
    except ValueError as e:
        logger.warning("URL summarization validation error: %s", e, extra={"trace_id": trace_id})
        raise HTTPException(status_code=422, detail=str(e))
    except Exception:
        logger.exception("URL summarization failed", extra={"trace_id": trace_id})
        _raise_summarize_error(trace_id)


@router.post("/summarize/pdf", response_model=SummaryResponse)
async def summarize_pdf(request: Request, file: UploadFile):
    """
    Summarize an uploaded PDF.
    Extracts text with PyPDF2, summarizes with Gemini, returns summary + trace_id.
    """
    trace_id = _trace_id(request)
    if not file.filename or not file.filename.lower().endswith(PDF_EXTENSION):
        raise HTTPException(
            status_code=422,
            detail="File must be a PDF (filename must end with .pdf)",
        )
    content_type = file.content_type or ""
    if content_type and content_type.lower() != PDF_CONTENT_TYPE:
        raise HTTPException(
            status_code=422,
            detail="File must have content type application/pdf",
        )
    try:
        content = await file.read()
    except Exception as e:
        logger.warning("Failed to read uploaded file: %s", e, extra={"trace_id": trace_id})
        raise HTTPException(status_code=422, detail="Failed to read uploaded file")
    if len(content) > MAX_PDF_BYTES:
        raise HTTPException(
            status_code=422,
            detail=f"PDF must be smaller than {MAX_PDF_SIZE_MB} MB",
        )
    if len(content) == 0:
        raise HTTPException(status_code=422, detail="Uploaded file is empty")
    logger.info("Summarizing PDF", extra={"trace_id": trace_id, "upload_filename": file.filename})
    try:
        text = extract_text_from_pdf(content)
        summary = summarize_text(text)
        return SummaryResponse(summary=summary, trace_id=trace_id)
    except PyPdfError as e:
        logger.warning("PDF read error: %s", e, extra={"trace_id": trace_id})
        raise HTTPException(
            status_code=422,
            detail=f"Invalid or unreadable PDF: {e!s}",
        )
    except ValueError as e:
        logger.warning("PDF summarization validation error: %s", e, extra={"trace_id": trace_id})
        raise HTTPException(status_code=422, detail=str(e))
    except Exception:
        logger.exception("PDF summarization failed", extra={"trace_id": trace_id})
        _raise_summarize_error(trace_id)


@router.post("/ask", response_model=AskResponse)
async def ask(request: Request, body: AskRequest):
    """
    Ask a question about a document/summary or ask the assistant to present itself.
    Provide 'context' (document or summary text) to ask about content; omit it for
    questions like 'Who are you?'.
    """
    trace_id = _trace_id(request)
    question = (body.question or "").strip()
    if not question:
        raise HTTPException(status_code=422, detail="Question cannot be empty")
    logger.info(
        "Ask",
        extra={"trace_id": trace_id, "has_context": bool(body.context and body.context.strip())},
    )
    try:
        answer = answer_question(question=question, context=body.context)
        return AskResponse(answer=answer, trace_id=trace_id)
    except ValueError as e:
        logger.warning("Ask validation error: %s", e, extra={"trace_id": trace_id})
        raise HTTPException(status_code=422, detail=str(e))
    except Exception:
        logger.exception("Ask failed", extra={"trace_id": trace_id})
        _raise_summarize_error(trace_id)
