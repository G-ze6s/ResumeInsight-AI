"""Tests for missing skills and evidence-based recommendations."""

from app.services.job_analyzer import JobAnalyzer
from app.services.missing_skill_analyzer import compare_skills
from app.services.recommendation_engine import RecommendationEngine
from app.services.skill_extractor import SkillExtractor


def test_skill_gaps_recognize_aliases_and_classify_additional_skills() -> None:
    extractor = SkillExtractor()
    resume_skills = extractor.extract("Skills\nPython, JS, Git and Tableau")
    job = JobAnalyzer(extractor).analyze(
        "Required: JavaScript and Python.\nPreferred: Docker.\nSQL experience."
    )
    gaps = compare_skills(resume_skills, job)

    assert gaps.matching_skills == ["JavaScript", "Python"]
    assert gaps.missing_required_skills == []
    assert gaps.missing_preferred_skills == ["Docker"]
    assert gaps.missing_unspecified_skills == ["SQL"]
    assert gaps.additional_resume_skills == ["Git", "Tableau"]


def test_explicit_disclaimer_is_separate_from_missing_evidence() -> None:
    extractor = SkillExtractor()
    resume = "Skills\nPython\nNo experience with Django."
    job = JobAnalyzer(extractor).analyze("Required: Python and Django.")
    gaps = compare_skills(
        extractor.extract(resume), job, extractor.extract_explicitly_disclaimed(resume)
    )
    assert gaps.missing_required_skills == ["Django"]
    assert gaps.explicitly_disclaimed_skills == ["Django"]


def test_recommendations_do_not_assert_missing_skill_is_owned() -> None:
    extractor = SkillExtractor()
    resume = "Skills\nPython\nNo experience with Django."
    job = JobAnalyzer(extractor).analyze("Required: Python and Django.")
    gaps = compare_skills(
        extractor.extract(resume), job, extractor.extract_explicitly_disclaimed(resume)
    )
    report = RecommendationEngine().generate(gaps, extractor.extract(resume), job.skills_by_category)

    recommendation = report.recommendations[0]
    assert recommendation.skill == "Django"
    assert recommendation.evidence_status == "explicitly_disclaimed"
    assert "Do not list it as a current skill" in recommendation.suggestion
    assert report.truthful_keywords == ["Python"]
