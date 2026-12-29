"""Evidence-based suggestions based on the detected skill gap analysis."""

from dataclasses import dataclass
from typing import List, Mapping, Sequence

from app.services.missing_skill_analyzer import SkillGapAnalysis


@dataclass(frozen=True)
class Recommendation:
    """A practical suggestion with a clear evidence label."""

    skill: str
    priority: str
    evidence_status: str
    suggestion: str


@dataclass(frozen=True)
class RecommendationReport:
    """Suggestions and job terms that are already supported by resume evidence."""

    recommendations: List[Recommendation]
    truthful_keywords: List[str]


class RecommendationEngine:
    """Create next steps without asserting that the candidate has a skill."""

    _PROJECT_IDEAS: Mapping[str, str] = {
        "programming_languages": "Build a small, complete project in this language and document your own contribution.",
        "frameworks": "Create a focused application with this framework and describe the features you implemented.",
        "tools": "Use this tool in a reproducible project workflow and record the specific work you performed.",
        "ai_ml": "Complete a small applied project with this topic, then describe the data, method, and evaluation.",
    }

    def generate(
        self,
        gaps: SkillGapAnalysis,
        resume_skills_by_category: Mapping[str, Sequence[str]],
        job_skills_by_category: Mapping[str, Sequence[str]],
    ) -> RecommendationReport:
        """Generate prioritized gap suggestions and supported job keywords."""
        skill_category = {
            skill.casefold(): category
            for category, skills in job_skills_by_category.items()
            for skill in skills
        }
        disclaimed = {skill.casefold() for skill in gaps.explicitly_disclaimed_skills}
        recommendations: List[Recommendation] = []

        for priority, missing in (
            ("Required", gaps.missing_required_skills),
            ("Preferred", gaps.missing_preferred_skills),
            ("Unspecified", gaps.missing_unspecified_skills),
        ):
            for skill in missing:
                category = skill_category.get(skill.casefold(), "")
                project_idea = self._PROJECT_IDEAS.get(
                    category,
                    "If you gain this skill, document the concrete work and outcome in your resume.",
                )
                if skill.casefold() in disclaimed:
                    status = "explicitly_disclaimed"
                    suggestion = (
                        f"Your resume explicitly says you have no experience or familiarity with {skill}. "
                        f"Treat it as a learning goal; {project_idea} Do not list it as a current skill until that is accurate."
                    )
                else:
                    status = "missing_from_resume"
                    suggestion = (
                        f"The resume does not show evidence for {skill}; this does not establish whether you know it. "
                        "If you have relevant experience, add a truthful example with your contribution and outcome. "
                        f"Otherwise, {project_idea}"
                    )
                recommendations.append(
                    Recommendation(skill=skill, priority=priority, evidence_status=status, suggestion=suggestion)
                )

        supported = {skill.casefold() for skill in gaps.matching_skills}
        truthful_keywords = sorted(
            (skill for skills in job_skills_by_category.values() for skill in skills if skill.casefold() in supported),
            key=str.casefold,
        )
        return RecommendationReport(recommendations=recommendations, truthful_keywords=truthful_keywords)
