"""FastAPI endpoint tests using generated in-memory resumes."""

from io import BytesIO

import pymupdf
import numpy as np
import pytest
from fastapi.testclient import TestClient

from app.main import create_app
from app.services.resume_analyzer import ResumeAnalyzer
from app.services.similarity_engine import SimilarityEngine
from app.services.upload_store import UploadStore


class FixedEmbedder:
    def encode(self, sentences: list[str], **kwargs: object) -> np.ndarray:
        return np.array([[1.0, 0.0], [1.0, 0.0]])


def make_resume_pdf() -> bytes:
    memory_file = BytesIO()
    document = pymupdf.open()
    page = document.new_page()
    page.insert_text((72, 72), "Skills\nPython SQL\nBuilt data tools using Python and SQL.")
    document.save(memory_file)
    document.close()
    return memory_file.getvalue()


def make_client() -> TestClient:
    analyzer = ResumeAnalyzer(similarity_engine=SimilarityEngine(embedder=FixedEmbedder()))
    return TestClient(create_app(analyzer, UploadStore(ttl_seconds=60)))


def test_health_endpoint() -> None:
    response = make_client().get("/api/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_upload_and_analyze_endpoints() -> None:
    client = make_client()
    upload = client.post(
        "/api/resume/upload",
        files={"file": ("resume.pdf", make_resume_pdf(), "application/pdf")},
    )
    assert upload.status_code == 200
    assert upload.json()["file_type"] == "pdf"
    assert upload.json()["extracted_character_count"] > 0

    analysis = client.post(
        "/api/resume/analyze",
        json={
            "resume_id": upload.json()["resume_id"],
            "job_description": "Required: Python and SQL skills for a data analyst.",
        },
    )
    assert analysis.status_code == 200
    result = analysis.json()
    assert result["matching_skills"] == ["Python", "SQL"]
    score = result["scores"]
    expected_score = 0.40 * score["skill_match"] + 0.30 * score["semantic_similarity"] + 0.30 * score["keyword_similarity"]
    assert score["overall_score"] == pytest.approx(expected_score, abs=0.01)
    assert "not a hiring probability" in result["scores"]["interpretation"]


def test_upload_rejects_unsupported_and_invalid_files() -> None:
    client = make_client()
    unsupported = client.post(
        "/api/resume/upload", files={"file": ("resume.txt", b"hello", "text/plain")}
    )
    invalid_pdf = client.post(
        "/api/resume/upload", files={"file": ("resume.pdf", b"invalid", "application/pdf")}
    )
    assert unsupported.status_code == 415
    assert "PDF or DOCX" in unsupported.json()["detail"]
    assert invalid_pdf.status_code == 400


def test_analyze_requires_a_valid_recent_upload() -> None:
    response = make_client().post(
        "/api/resume/analyze",
        json={"resume_id": "unknown", "job_description": "A sufficiently long job description."},
    )
    assert response.status_code == 404
