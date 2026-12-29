"""FastAPI endpoints for upload, analysis, and service health."""

from fastapi import APIRouter, File, HTTPException, Request, UploadFile, status

from app.config import MAX_UPLOAD_BYTES
from app.models.schemas import (
    AnalyzeRequest,
    AnalyzeResponse,
    HealthResponse,
    ScoreResponse,
    UploadResponse,
)
from app.services.docx_extractor import extract_docx_text
from app.services.pdf_extractor import ResumeExtractionError, extract_pdf_text

router = APIRouter(prefix="/api")


@router.get("/health", response_model=HealthResponse)
def health() -> HealthResponse:
    return HealthResponse()


@router.post("/resume/upload", response_model=UploadResponse)
async def upload_resume(request: Request, file: UploadFile = File(...)) -> UploadResponse:
    filename = file.filename or ""
    extension = filename.rsplit(".", 1)[-1].lower() if "." in filename else ""
    if extension not in {"pdf", "docx"}:
        raise HTTPException(status_code=415, detail="Upload a PDF or DOCX resume.")

    content = await file.read(MAX_UPLOAD_BYTES + 1)
    await file.close()
    if len(content) > MAX_UPLOAD_BYTES:
        raise HTTPException(
            status_code=status.HTTP_413_REQUEST_ENTITY_TOO_LARGE,
            detail=f"The resume is larger than the {MAX_UPLOAD_BYTES // (1024 * 1024)} MB limit.",
        )
    if not content:
        raise HTTPException(status_code=400, detail="The uploaded file is empty.")

    try:
        text = extract_pdf_text(content) if extension == "pdf" else extract_docx_text(content)
    except ResumeExtractionError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc

    resume_id = request.app.state.upload_store.add(text, extension)
    return UploadResponse(
        resume_id=resume_id,
        file_type=extension,
        extracted_character_count=len(text),
    )


@router.post("/resume/analyze", response_model=AnalyzeResponse)
def analyze_resume(payload: AnalyzeRequest, request: Request) -> AnalyzeResponse:
    resume_text = request.app.state.upload_store.get_text(payload.resume_id)
    if resume_text is None:
        raise HTTPException(status_code=404, detail="Resume upload expired or was not found. Upload it again.")
    if not payload.job_description.strip():
        raise HTTPException(status_code=422, detail="Enter a job description to analyze.")

    result = request.app.state.resume_analyzer.analyze(
        resume_text, payload.job_description, use_ollama=payload.use_ollama
    )
    job = result.job_analysis
    scores = result.scores
    return AnalyzeResponse(
        scores=ScoreResponse(
            overall_score=scores.overall_score,
            skill_match=scores.skill_match,
            semantic_similarity=scores.semantic_similarity,
            keyword_similarity=scores.keyword_similarity,
            formula=scores.formula,
            interpretation=(
                "This is an application-defined resume relevance score. It is not a hiring "
                "probability or a guaranteed recruiter score."
            ),
        ),
        resume_skills_by_category=result.resume_skills_by_category,
        job_skills_by_category=job.skills_by_category,
        required_skills=job.required_skills,
        preferred_skills=job.preferred_skills,
        unspecified_skills=job.unspecified_skills,
        job_keywords=job.keywords,
        matching_skills=result.gaps.matching_skills,
        missing_required_skills=result.gaps.missing_required_skills,
        missing_preferred_skills=result.gaps.missing_preferred_skills,
        missing_unspecified_skills=result.gaps.missing_unspecified_skills,
        additional_resume_skills=result.gaps.additional_resume_skills,
        explicitly_disclaimed_skills=result.gaps.explicitly_disclaimed_skills,
        recommendations=[
            {
                "skill": item.skill,
                "priority": item.priority,
                "evidence_status": item.evidence_status,
                "suggestion": item.suggestion,
            }
            for item in result.recommendations.recommendations
        ],
        truthful_keywords=result.recommendations.truthful_keywords,
        detected_sections=result.sections,
        missing_sections=result.missing_sections,
        ollama_recommendations=result.ollama.text,
        ollama_status=result.ollama.status,
    )
