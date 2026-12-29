"""Compare resume evidence with job requirements."""

from dataclasses import dataclass
from typing import Dict, Iterable, List, Mapping, Set

from app.services.job_analyzer import JobAnalysis


@dataclass(frozen=True)
class SkillGapAnalysis:
    """Skill sets found by comparing resume evidence and job requirements."""

    matching_skills: List[str]
    missing_required_skills: List[str]
    missing_preferred_skills: List[str]
    missing_unspecified_skills: List[str]
    additional_resume_skills: List[str]
    explicitly_disclaimed_skills: List[str]


def _flatten(skills_by_category: Mapping[str, Iterable[str]]) -> Set[str]:
    """Build a case-insensitive set while retaining canonical display names."""
    return {
        skill.strip()
        for skills in skills_by_category.values()
        for skill in skills
        if skill.strip()
    }


def compare_skills(
    resume_skills_by_category: Mapping[str, Iterable[str]],
    job_analysis: JobAnalysis,
    explicitly_disclaimed_by_category: Mapping[str, Iterable[str]] | None = None,
) -> SkillGapAnalysis:
    """Classify overlap and skill gaps using canonical taxonomy names."""
    resume_skills = _flatten(resume_skills_by_category)
    resume_lookup = {skill.casefold(): skill for skill in resume_skills}
    job_skills = _flatten(job_analysis.skills_by_category)

    def canonical_matches(skills: Iterable[str]) -> List[str]:
        return sorted(
            (resume_lookup[name.casefold()] for name in skills if name.casefold() in resume_lookup),
            key=str.casefold,
        )

    missing_required = sorted(
        (skill for skill in job_analysis.required_skills if skill.casefold() not in resume_lookup),
        key=str.casefold,
    )
    missing_preferred = sorted(
        (skill for skill in job_analysis.preferred_skills if skill.casefold() not in resume_lookup),
        key=str.casefold,
    )
    missing_unspecified = sorted(
        (skill for skill in job_analysis.unspecified_skills if skill.casefold() not in resume_lookup),
        key=str.casefold,
    )
    explicit = _flatten(explicitly_disclaimed_by_category or {})
    explicit_lookup = {skill.casefold(): skill for skill in explicit}
    missing_names = {skill.casefold() for skill in missing_required + missing_preferred + missing_unspecified}

    return SkillGapAnalysis(
        matching_skills=canonical_matches(job_skills),
        missing_required_skills=missing_required,
        missing_preferred_skills=missing_preferred,
        missing_unspecified_skills=missing_unspecified,
        additional_resume_skills=sorted(
            (skill for skill in resume_skills if skill.casefold() not in {x.casefold() for x in job_skills}),
            key=str.casefold,
        ),
        explicitly_disclaimed_skills=sorted(
            (explicit_lookup[name] for name in missing_names if name in explicit_lookup),
            key=str.casefold,
        ),
    )
