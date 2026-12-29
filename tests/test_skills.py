"""Tests for skill taxonomy matching and job requirement classification."""

from app.services.job_analyzer import JobAnalyzer
from app.services.skill_extractor import SkillExtractor


def test_skill_extraction_groups_canonical_names_and_aliases() -> None:
    result = SkillExtractor().extract(
        "Skills\nPython, JS, React.js, ML, NLP, K8s and PowerBI"
    )
    assert result["programming_languages"] == ["JavaScript", "Python"]
    assert result["frameworks"] == ["React"]
    assert result["tools"] == ["Kubernetes", "Power BI"]
    assert result["ai_ml"] == ["Machine Learning", "Natural Language Processing"]


def test_skill_matching_respects_word_boundaries_and_evidence() -> None:
    result = SkillExtractor().extract(
        "Experience\nDeveloped a JavaScript application.\n"
        "My favorite animal is a python.\nNo experience with Django."
    )
    assert result["programming_languages"] == ["JavaScript"]
    assert result["frameworks"] == []


def test_c_language_requires_programming_context() -> None:
    result = SkillExtractor().extract("Skills\nC, C++ and Java")
    assert "C" in result["programming_languages"]
    assert "C++" in result["programming_languages"]


def test_job_analyzer_separates_required_preferred_and_unspecified() -> None:
    result = JobAnalyzer().analyze(
        "Required: Python and SQL experience.\n"
        "Nice to have: Docker.\nExperience with React is a plus."
    )
    assert result.required_skills == ["Python", "SQL"]
    assert result.preferred_skills == ["Docker", "React"]
    assert result.unspecified_skills == []
    assert result.keywords == ["Docker", "Python", "React", "SQL"]
