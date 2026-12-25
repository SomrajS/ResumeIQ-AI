
import os
import re
import pymupdf

from pathlib import Path
from dotenv import load_dotenv

from fastapi import (
    FastAPI,
    UploadFile,
    File,
    Form,
    HTTPException,
    Depends,
    Request
)

from fastapi.middleware.cors import CORSMiddleware
from starlette.concurrency import run_in_threadpool
from starlette.responses import JSONResponse

from error_handlers import rate_limit_handler
from slowapi.errors import RateLimitExceeded

from analyzer import analyze_resume

from database import (
    init_db,
    save_analysis,
    get_history,
    get_analysis,
    delete_analysis
)

from routes_auth import (
    router as auth_router,
    get_current_user
)

from rate_limiter import limiter
from ai_quota import init_ai_quota, reserve_ai_usage


# =====================================
# ENVIRONMENT CONFIGURATION
# =====================================

load_dotenv(Path(__file__).resolve().parent / ".env")

MAX_FILE_SIZE = 5 * 1024 * 1024
MAX_REQUEST_SIZE = 6 * 1024 * 1024
MAX_PDF_PAGES = 20
MAX_RESUME_LENGTH = 30000
MAX_JD_LENGTH = 15000

FRONTEND_URL = os.getenv("FRONTEND_URL", "").strip().rstrip("/")

allowed_origins = [
    "http://localhost:5173",
    "http://localhost:4173"
]

if FRONTEND_URL:
    allowed_origins.append(FRONTEND_URL)


# =====================================
# REQUEST SIZE PROTECTION
# =====================================

class RequestSizeLimitMiddleware:

    def __init__(self, app):
        self.app = app

    async def __call__(self, scope, receive, send):

        if scope["type"] != "http":
            await self.app(scope, receive, send)
            return

        if scope["path"] not in (
            "/extract-resume",
            "/analyze-resume"
        ):
            await self.app(scope, receive, send)
            return

        headers = dict(scope.get("headers", []))

        content_length = headers.get(b"content-length")

        if content_length is not None:
            try:
                size = int(content_length)
                if size < 0:
                    raise ValueError()
            except ValueError:
                response = JSONResponse(
                    status_code=400,
                    content={"detail": "Invalid request size."}
                )
                await response(scope, receive, send)
                return

            if size > MAX_REQUEST_SIZE:
                response = JSONResponse(
                    status_code=413,
                    content={"detail": "Request is too large."}
                )
                await response(scope, receive, send)
                return

        body = bytearray()

        while True:

            message = await receive()

            if message["type"] == "http.disconnect":
                return

            if message["type"] != "http.request":
                continue

            chunk = message.get("body", b"")

            if len(body) + len(chunk) > MAX_REQUEST_SIZE:
                response = JSONResponse(
                    status_code=413,
                    content={"detail": "Request is too large."}
                )
                await response(scope, receive, send)
                return

            body.extend(chunk)

            if not message.get("more_body", False):
                break

        delivered = False

        async def replay_receive():
            nonlocal delivered

            if not delivered:
                delivered = True
                return {
                    "type": "http.request",
                    "body": bytes(body),
                    "more_body": False
                }

            return await receive()

        await self.app(scope, replay_receive, send)


# =====================================
# INITIALIZE APPLICATION
# =====================================

app = FastAPI(
    title="ResumeIQ AI Backend",
    version="1.0.0",
    description="AI-powered resume analysis API"
)


# =====================================
# RATE LIMITER CONFIGURATION
# =====================================

app.state.limiter = limiter

app.add_exception_handler(
    RateLimitExceeded,
    rate_limit_handler
)


# =====================================
# INITIALIZE DATABASE
# =====================================

init_db()
init_ai_quota()


# =====================================
# AUTHENTICATION ROUTES
# =====================================

app.include_router(auth_router)


# =====================================
# MIDDLEWARE CONFIGURATION
# =====================================

app.add_middleware(RequestSizeLimitMiddleware)

app.add_middleware(
    CORSMiddleware,
    allow_origins=allowed_origins,
    allow_credentials=False,
    allow_methods=["GET", "POST", "DELETE", "OPTIONS"],
    allow_headers=["Authorization", "Content-Type"]
)


# =====================================
# HOME API
# =====================================

@app.get("/")
def home():

    return {
        "message": "ResumeIQ AI Backend is running!",
        "status": "success",
        "version": "1.0.0"
    }


# =====================================
# HEALTH CHECK API
# =====================================

@app.get("/health")
def health_check():

    return {
        "status": "healthy",
        "service": "ResumeIQ AI Backend"
    }


# =====================================
# PDF TEXT EXTRACTION
# =====================================

def read_pdf_text(contents):

    try:

        with pymupdf.open(
            stream=contents,
            filetype="pdf"
        ) as document:

            if document.needs_pass:
                raise HTTPException(
                    status_code=400,
                    detail="Password-protected PDFs are not supported."
                )

            if document.page_count > MAX_PDF_PAGES:
                raise HTTPException(
                    status_code=400,
                    detail="PDF must contain no more than 20 pages."
                )

            pages = []

            for page in document:
                pages.append(page.get_text())

            return "\n".join(pages)

    except HTTPException:
        raise

    except Exception:
        raise HTTPException(
            status_code=400,
            detail="Unable to read the PDF file."
        )


async def extract_pdf(file):

    try:

        if not (file.filename or "").lower().endswith(".pdf"):
            raise HTTPException(
                status_code=400,
                detail="Please upload a PDF file."
            )

        contents = await file.read(MAX_FILE_SIZE + 1)

        if len(contents) > MAX_FILE_SIZE:
            raise HTTPException(
                status_code=413,
                detail="Maximum file size is 5 MB."
            )

        if not contents.startswith(b"%PDF-"):
            raise HTTPException(
                status_code=400,
                detail="Invalid PDF file."
            )

        text = await run_in_threadpool(
            read_pdf_text,
            contents
        )

        if not text.strip():
            raise HTTPException(
                status_code=400,
                detail="No readable text found in the PDF."
            )

        return text

    finally:
        await file.close()


# =====================================
# PROTECTED PDF EXTRACTION API
# =====================================

@app.post("/extract-resume")
@limiter.limit("5/minute")
async def extract_resume(
    request: Request,
    file: UploadFile = File(...),
    user: dict = Depends(get_current_user)
):

    text = await extract_pdf(file)

    return {
        "filename": file.filename,
        "resume_text": text,
        "word_count": len(text.split()),
        "status": "success"
    }


# =====================================
# PROTECTED AI RESUME ANALYSIS API
# =====================================

@app.post("/analyze-resume")
@limiter.limit("3/minute;10/day")
async def analyze(
    request: Request,
    file: UploadFile = File(...),
    job_description: str = Form(...),
    user: dict = Depends(get_current_user)
):

    if not job_description.strip():
        raise HTTPException(
            status_code=400,
            detail="Job description is required."
        )

    if len(job_description) > MAX_JD_LENGTH:
        raise HTTPException(
            status_code=400,
            detail="Job description is too long."
        )

    resume_text = await extract_pdf(file)

    word_count = len(resume_text.split())


    # REMOVE EMAIL ADDRESSES

    clean_text = re.sub(
        r"[\w.+-]+@[\w.-]+\.[A-Za-z]{2,}",
        "[EMAIL REMOVED]",
        resume_text
    )


    # REMOVE PHONE NUMBERS

    clean_text = re.sub(
        r"(?<!\w)\+?\d[\d ()-]{8,}\d(?!\w)",
        "[PHONE REMOVED]",
        clean_text
    )


    # CHECK DAILY AI USAGE LIMIT

    await run_in_threadpool(
        reserve_ai_usage,
        user["id"]
    )

    # GEMINI AI ANALYSIS

    try:

        print(
            f"Starting AI analysis for user {user['id']}",
            flush=True
        )

        analysis = await run_in_threadpool(
            analyze_resume,
            clean_text[:MAX_RESUME_LENGTH],
            job_description
        )

        print(
            "AI analysis completed successfully!",
            flush=True
        )

    except Exception as e:

        print(
            "AI analysis error:",
            type(e).__name__,
            flush=True
        )

        raise HTTPException(
            status_code=503,
            detail="AI analysis unavailable. Please try again."
        )


    # SAVE ANALYSIS TO POSTGRESQL

    analysis_id = None
    saved_to_history = False

    try:

        analysis_id = await run_in_threadpool(
            save_analysis,
            file.filename,
            word_count,
            analysis,
            user["id"]
        )

        saved_to_history = True

        print(
            f"Analysis {analysis_id} saved for user {user['id']}",
            flush=True
        )

    except Exception as e:

        print(
            "Database save error:",
            type(e).__name__,
            flush=True
        )


    # RETURN ANALYSIS RESULT

    return {
        "id": analysis_id,
        "filename": file.filename,
        "word_count": word_count,
        "analysis": analysis,
        "saved_to_history": saved_to_history,
        "status": "success"
    }


# =====================================
# GET PRIVATE ANALYSIS HISTORY
# =====================================

@app.get("/history")
@limiter.limit("30/minute")
def history(
    request: Request,
    user: dict = Depends(get_current_user)
):

    return {
        "history": get_history(user["id"]),
        "status": "success"
    }


# =====================================
# GET PRIVATE ANALYSIS REPORT
# =====================================

@app.get("/history/{analysis_id}")
@limiter.limit("30/minute")
def history_details(
    request: Request,
    analysis_id: int,
    user: dict = Depends(get_current_user)
):

    report = get_analysis(
        analysis_id,
        user["id"]
    )

    if report is None:
        raise HTTPException(
            status_code=404,
            detail="Analysis report not found."
        )

    return report


# =====================================
# DELETE PRIVATE ANALYSIS REPORT
# =====================================

@app.delete("/history/{analysis_id}")
@limiter.limit("10/minute")
def remove_history(
    request: Request,
    analysis_id: int,
    user: dict = Depends(get_current_user)
):

    deleted = delete_analysis(
        analysis_id,
        user["id"]
    )

    if not deleted:
        raise HTTPException(
            status_code=404,
            detail="Analysis report not found."
        )

    return {
        "message": "Analysis report deleted successfully.",
        "status": "success"
    }
