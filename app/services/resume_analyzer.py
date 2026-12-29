"""Orchestrate the reusable services into one resume-job analysis."""

from dataclasses import dataclass
from typing import Dict, List, Optional

from app.config import OLLAMA_BASE_URL, OLLAMA_MODEL, SENTENCE_MODEL_DEVICE, SENTENCE_MODEL_NAME
from app.services.job_analyzer import JobAnalysis, JobAnalyzer
from app.services.missing_skill_analyzer import SkillGapAnalysis, compare_skills
from app.services.recommendation_engine import RecommendationReport, RecommendationEngine
from app.services.similarity_engine import MatchScores, SimilarityEngine
from app.services.skill_extractor import SkillExtractor
from app.services.section_detector import detect_sections
from app.services.ollama_client import OllamaClient, OllamaResult


@dataclass(frozen=True)
class ResumeAnalysisResult:
    resume_skills_by_category: Dict[str, List[str]]
    job_analysis: JobAnalysis
    gaps: SkillGapAnalysis
    recommendations: RecommendationReport
    scores: MatchScores
    sections: Dict[str, List[str]]
    missing_sections: List[str]
    ollama: OllamaResult


class ResumeAnalyzer:
    """Connect extraction and matching components without owning API concerns."""

    def __init__(self, similarity_engine: Optional[SimilarityEngine] = None, ollama_client: Optional[OllamaClient] = None) -> None:
        self.skill_extractor = SkillExtractor()
        self.job_analyzer = JobAnalyzer(self.skill_extractor)
        self.recommendation_engine = RecommendationEngine()
        self.similarity_engine = similarity_engine or SimilarityEngine(
            model_name=SENTENCE_MODEL_NAME, device=SENTENCE_MODEL_DEVICE
        )
        self.ollama_client = ollama_client or OllamaClient(OLLAMA_BASE_URL, OLLAMA_MODEL)

    def analyze(self, resume_text: str, job_description: str, use_ollama: bool = False) -> ResumeAnalysisResult:
        resume_skills = self.skill_extractor.extract(resume_text)
        disclaimed = self.skill_extractor.extract_explicitly_disclaimed(resume_text)
        job = self.job_analyzer.analyze(job_description)
        gaps = compare_skills(resume_skills, job, disclaimed)
        recommendations = self.recommendation_engine.generate(
            gaps, resume_skills, job.skills_by_category
        )
        job_skills = [skill for skills in job.skills_by_category.values() for skill in skills]
        scores = self.similarity_engine.compare(
            resume_text, job_description,
            [skill for skills in resume_skills.values() for skill in skills],
            job_skills,
        )
        return ResumeAnalysisResult(
            resume_skills_by_category=resume_skills,
            job_analysis=job,
            gaps=gaps,
            recommendations=recommendations,
            scores=scores,
            sections=detect_sections(resume_text),
            missing_sections=sorted(
                {"education", "skills", "experience", "projects", "certifications"}
                - set(detect_sections(resume_text))
            ),
            ollama=(
                self.ollama_client.recommend(
                    gaps.matching_skills,
                    gaps.missing_required_skills + gaps.missing_preferred_skills + gaps.missing_unspecified_skills,
                )
                if use_ollama else OllamaResult("", "Ollama disabled; rule-based recommendations are shown.")
            ),
        )
