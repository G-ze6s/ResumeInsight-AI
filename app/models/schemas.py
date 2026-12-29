"""Validated API response shapes for the resume analysis workflow."""

from typing import Dict, List

from pydantic import BaseModel, Field


class HealthResponse(BaseModel):
    status: str = "ok"


class UploadResponse(BaseModel):
    resume_id: str
    file_type: str
    extracted_character_count: int = Field(ge=1)


class AnalyzeRequest(BaseModel):
    resume_id: str = Field(min_length=1)
    job_description: str = Field(min_length=20, max_length=50_000)
    use_ollama: bool = False


class ScoreResponse(BaseModel):
    overall_score: float = Field(ge=0, le=100)
    skill_match: float = Field(ge=0, le=100)
    semantic_similarity: float = Field(ge=0, le=100)
    keyword_similarity: float = Field(ge=0, le=100)
    formula: str
    interpretation: str


class RecommendationResponse(BaseModel):
    skill: str
    priority: str
    evidence_status: str
    suggestion: str


class AnalyzeResponse(BaseModel):
    scores: ScoreResponse
    resume_skills_by_category: Dict[str, List[str]]
    job_skills_by_category: Dict[str, List[str]]
    required_skills: List[str]
    preferred_skills: List[str]
    unspecified_skills: List[str]
    job_keywords: List[str]
    matching_skills: List[str]
    missing_required_skills: List[str]
    missing_preferred_skills: List[str]
    missing_unspecified_skills: List[str]
    additional_resume_skills: List[str]
    explicitly_disclaimed_skills: List[str]
    recommendations: List[RecommendationResponse]
    truthful_keywords: List[str]
    detected_sections: Dict[str, List[str]]
    missing_sections: List[str]
    ollama_recommendations: str
    ollama_status: str
