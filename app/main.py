"""FastAPI application entry point."""

from fastapi import FastAPI

from app.api.routes import router
from app.services.resume_analyzer import ResumeAnalyzer
from app.services.upload_store import UploadStore


def create_app(
    resume_analyzer: ResumeAnalyzer | None = None,
    upload_store: UploadStore | None = None,
) -> FastAPI:
    """Build an app instance; arguments make API tests deterministic."""
    application = FastAPI(
        title="AI Resume Analyzer API",
        description="Local resume extraction and job relevance analysis.",
        version="0.1.0",
    )
    application.state.resume_analyzer = resume_analyzer or ResumeAnalyzer()
    application.state.upload_store = upload_store or UploadStore()
    application.include_router(router)
    return application


app = create_app()
