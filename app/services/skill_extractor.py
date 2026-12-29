"""Taxonomy-driven technical skill extraction with spaCy phrase matching."""

import json
import re
from pathlib import Path
from typing import Dict, List, Mapping, Optional, Tuple

import spacy
from spacy.matcher import PhraseMatcher

DEFAULT_TAXONOMY_PATH = Path(__file__).resolve().parents[2] / "data" / "skills_taxonomy.json"


class SkillExtractor:
    """Find known skills and aliases while requiring resume evidence context."""

    _EVIDENCE_WORDS = re.compile(
        r"\b(skills?|experience|experienced|proficient|knowledge|coursework|"
        r"built|developed|created|implemented|used|using|designed|worked with|"
        r"familiar with|hands-on|programmed|engineered|trained|deployed)\b",
        re.IGNORECASE,
    )
    _NEGATED_SKILL = re.compile(
        r"\b(no experience with|no knowledge of|not experienced in|"
        r"not familiar with|unfamiliar with|without experience in|never used)\s*$",
        re.IGNORECASE,
    )

    def __init__(self, taxonomy_path: Optional[Path] = None) -> None:
        path = taxonomy_path or DEFAULT_TAXONOMY_PATH
        with path.open("r", encoding="utf-8") as taxonomy_file:
            taxonomy = json.load(taxonomy_file)
        self.taxonomy: Mapping[str, Mapping[str, List[str]]] = taxonomy

        # A blank English pipeline supplies tokenization without downloading a model.
        self.nlp = spacy.blank("en")
        self.matcher = PhraseMatcher(self.nlp.vocab, attr="LOWER")
        self._match_labels: Dict[str, Tuple[str, str, str]] = {}
        for category, skills in taxonomy.items():
            for canonical_name, aliases in skills.items():
                for alias in set([canonical_name, *aliases]):
                    label = f"{category}::{canonical_name}::{alias}"
                    self.matcher.add(label, [self.nlp.make_doc(alias)])
                    self._match_labels[label] = (category, canonical_name, alias)

    def extract(self, text: str, require_evidence: bool = True) -> Dict[str, List[str]]:
        """Return canonical skills grouped by category.

        Resume mentions count when they appear in a skills section or near
        evidence language. Explicitly negative evidence is not counted.
        """
        results: Dict[str, set[str]] = {category: set() for category in self.taxonomy}
        in_skills_section = False
        for line in text.splitlines():
            doc = self.nlp.make_doc(line)
            matches = self.matcher(doc)
            heading = line.strip().rstrip(":").strip()
            if re.fullmatch(r"(?:technical\s+)?skills?(?:\s+and\s+technologies)?", heading, re.I):
                in_skills_section = True
            elif re.fullmatch(
                r"(?:education|experience|work experience|projects?|certifications?|"
                r"achievements?|summary|profile|interests?)", heading, re.I,
            ):
                in_skills_section = False
            if not matches:
                continue
            section_line = bool(re.match(
                r"^\s*(technical\s+)?skills?(\s+and\s+technologies)?\s*[:|]?\s*$",
                line,
                re.IGNORECASE,
            ))
            for match_id, start, end in matches:
                category, canonical, alias = self._match_labels[self.nlp.vocab.strings[match_id]]
                span_start = max(0, doc[start].idx - 55)
                context = line[span_start:doc[end - 1].idx]
                if alias.casefold() in {"c", "c language"} and not in_skills_section and not self._c_is_unambiguous(line, doc[start:end].text):
                    continue
                if self._NEGATED_SKILL.search(context):
                    continue
                if not require_evidence or in_skills_section or section_line or self._EVIDENCE_WORDS.search(line):
                    results[category].add(canonical)
        return {category: sorted(names) for category, names in results.items()}

    def extract_explicitly_disclaimed(self, text: str) -> Dict[str, List[str]]:
        """Find skills preceded by clear statements of no experience or knowledge.

        These statements are kept separate from skills supported by the resume;
        they are not treated as a judgment of the candidate's overall ability.
        """
        results: Dict[str, set[str]] = {category: set() for category in self.taxonomy}
        for line in text.splitlines():
            doc = self.nlp.make_doc(line)
            for match_id, start, end in self.matcher(doc):
                context = line[max(0, doc[start].idx - 55):doc[end - 1].idx]
                if self._NEGATED_SKILL.search(context):
                    category, canonical, _alias = self._match_labels[
                        self.nlp.vocab.strings[match_id]
                    ]
                    results[category].add(canonical)
        return {category: sorted(names) for category, names in results.items()}

    @staticmethod
    def _c_is_unambiguous(line: str, matched_text: str) -> bool:
        """Avoid interpreting the letter C as a language in ordinary prose."""
        span = matched_text.casefold()
        if span == "c language":
            return True
        token = matched_text
        return bool(re.search(r"\b(c\s*/\s*c\+\+|c\s+programming|programming\s+in\s+c)\b", line, re.I)) or token == "C" and bool(
            re.search(r"\b(language|programming|skills?)\b", line, re.I)
        )
