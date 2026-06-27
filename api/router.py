from __future__ import annotations

from fastapi import APIRouter, File, Form, HTTPException, Query, UploadFile
from starlette.concurrency import run_in_threadpool

from .db import fetch_history, insert_result
from .jobs import generate_job_links
from .models import HistoryResponse, JobsResponse, ScoreRequest, ScoreResponse, UploadResponse
from .service import analyze_resume, score_resume
from utils import extract_text_from_pdf


router = APIRouter(prefix="/api", tags=["api"])


@router.post("/score", response_model=ScoreResponse)
async def post_score(payload: ScoreRequest) -> ScoreResponse:
    # sklearn + TFIDF are CPU-bound; run in a thread to keep the event loop snappy
    result = await run_in_threadpool(score_resume, payload.resume, payload.job_description)
    await run_in_threadpool(insert_result, float(result["score"]), list(result["missing_keywords"]))
    return ScoreResponse(**result)


@router.post("/upload", response_model=UploadResponse)
async def post_upload(
    file: UploadFile = File(...),
    job_description: str = Form(...),
) -> UploadResponse:
    if not job_description or not job_description.strip():
        raise HTTPException(status_code=400, detail="Field 'job_description' must be a non-empty string.")

    try:
        extracted_text = await run_in_threadpool(extract_text_from_pdf, file.file)
    except Exception:
        raise HTTPException(
            status_code=400,
            detail="Unable to read PDF. Please upload a valid, text-based PDF resume.",
        )

    scored = await run_in_threadpool(score_resume, extracted_text, job_description)
    await run_in_threadpool(insert_result, float(scored["score"]), list(scored["missing_keywords"]))

    advanced = await run_in_threadpool(analyze_resume, extracted_text, job_description)
    return UploadResponse(
        extracted_text=extracted_text,
        ats_score=float(advanced["score"]),
        missing_keywords=list(advanced["missing_keywords"]),
        suggestions=list(advanced["suggestions"]),
        detected_role=advanced.get("detected_role"),
        matched_keywords=list(advanced.get("matched_keywords") or []),
        jd_keywords=list(advanced.get("jd_keywords") or []),
        skill_matches=list(advanced.get("skill_matches") or []),
        highlighted_resume_html=advanced.get("highlighted_resume_html"),
        ai_suggestions=list(advanced.get("ai_suggestions") or []),
        improved_resume_text=advanced.get("improved_resume_text"),
    )


@router.get("/history", response_model=HistoryResponse)
async def get_history(limit: int = Query(50, ge=1, le=500)) -> HistoryResponse:
    results = await run_in_threadpool(fetch_history, limit)
    return HistoryResponse(results=results)


@router.get("/jobs", response_model=JobsResponse)
async def get_jobs(
    role: str = Query(..., min_length=1, description="Job role, e.g. 'Data Scientist'"),
    location: str = Query(..., min_length=1, description="Location, e.g. 'India', 'Delhi', 'Remote'"),
) -> JobsResponse:
    links = await run_in_threadpool(generate_job_links, role, location)
    return JobsResponse(role=role, location=location, links=links)

