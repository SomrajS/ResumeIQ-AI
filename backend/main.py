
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

from error_handlers import rate_limit_handler
from slowapi.errors import RateLimitExceeded

import pymupdf
import re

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


# =====================================
# INITIALIZE APPLICATION
# =====================================

app = FastAPI(title="ResumeIQ AI Backend")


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


# =====================================
# AUTHENTICATION ROUTES
# =====================================

app.include_router(auth_router)


# =====================================
# CORS CONFIGURATION
# =====================================

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://localhost:4173"],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"]
)


# =====================================
# HOME API
# =====================================

@app.get("/")
def home():

    return {
        "message": "ResumeIQ AI Backend is running!",
        "status": "success"
    }


# =====================================
# PDF TEXT EXTRACTION
# =====================================

async def extract_pdf(file):

    if not (file.filename or "").lower().endswith(".pdf"):

        raise HTTPException(
            status_code=400,
            detail="Please upload a PDF file."
        )

    contents = await file.read(
        5 * 1024 * 1024 + 1
    )

    if len(contents) > 5 * 1024 * 1024:

        raise HTTPException(
            status_code=413,
            detail="Maximum file size is 5 MB."
        )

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

            text = ""

            for page in document:

                text += page.get_text() + "\n"

    except HTTPException:

        raise

    except Exception:

        raise HTTPException(
            status_code=400,
            detail="Unable to read the PDF file."
        )

    if not text.strip():

        raise HTTPException(
            status_code=400,
            detail="No readable text found in the PDF."
        )

    return text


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

    if len(job_description) > 15000:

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


    # GEMINI AI ANALYSIS

    try:

        print(
            f"Starting AI analysis for user {user['id']}",
            flush=True
        )

        analysis = await run_in_threadpool(
            analyze_resume,
            clean_text[:30000],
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


    # SAVE ANALYSIS TO DATABASE

    analysis_id = None

    saved_to_history = False

    try:

        analysis_id = save_analysis(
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
