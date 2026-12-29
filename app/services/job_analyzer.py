"""Extract taxonomy skills and classify job description mentions."""

import re
from dataclasses import dataclass
from typing import Dict, List

from app.services.skill_extractor import SkillExtractor


@dataclass(frozen=True)
class JobAnalysis:
    """Structured technical requirements found in a job description."""

    skills_by_category: Dict[str, List[str]]
    required_skills: List[str]
    preferred_skills: List[str]
    unspecified_skills: List[str]
    keywords: List[str]


class JobAnalyzer:
    """Parse job description skills using a shared configurable taxonomy."""

    _PREFERRED = re.compile(r"\b(preferred|preferably|nice[- ]to[- ]have|bonus|desirable|a plus|ideally)\b", re.I)
    _REQUIRED = re.compile(r"\b(required|must[- ]have|must|required qualification|essential|minimum qualification)\b", re.I)

    def __init__(self, skill_extractor: SkillExtractor | None = None) -> None:
        self.skill_extractor = skill_extractor or SkillExtractor()

    def analyze(self, text: str) -> JobAnalysis:
        by_category = self.skill_extractor.extract(text, require_evidence=False)
        required: set[str] = set()
        preferred: set[str] = set()
        unspecified: set[str] = set()
        detected = {skill for skills in by_category.values() for skill in skills}

        # Use a line as the smallest transparent context unit for classification.
        for line in text.splitlines():
            found_on_line = self.skill_extractor.extract(line, require_evidence=False)
            skills = {skill for names in found_on_line.values() for skill in names}
            for skill in skills:
                if self._PREFERRED.search(line):
                    preferred.add(skill)
                elif self._REQUIRED.search(line):
                    required.add(skill)
                else:
                    unspecified.add(skill)

        # Remove duplicate classifications when the same skill appears in multiple places.
        preferred -= required
        unspecified -= required | preferred
        keywords = sorted(detected)
        return JobAnalysis(
            skills_by_category=by_category,
            required_skills=sorted(required),
            preferred_skills=sorted(preferred),
            unspecified_skills=sorted(unspecified),
            keywords=keywords,
        )
