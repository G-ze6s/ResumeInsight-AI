"""Detect common resume sections from preserved text lines."""

import re
from typing import Dict, List

SECTION_ALIASES = {
    "education": ("education", "academic background"),
    "skills": ("skills", "technical skills", "skills and technologies", "technical skills and tools"),
    "experience": ("experience", "work experience", "professional experience", "employment history"),
    "projects": ("projects", "personal projects", "academic projects"),
    "certifications": ("certifications", "certificates", "licenses and certifications"),
    "achievements": ("achievements", "awards", "honors", "accomplishments"),
}


def detect_sections(text: str) -> Dict[str, List[str]]:
    """Return recognized section names and their captured text lines."""
    aliases = {
        re.sub(r"[^a-z0-9 ]", "", alias.casefold()): key
        for key, names in SECTION_ALIASES.items() for alias in names
    }
    found: Dict[str, List[str]] = {}
    current = None
    for raw_line in text.splitlines():
        line = raw_line.strip()
        normalized = re.sub(r"[^a-z0-9 ]", "", line.casefold()).strip()
        candidate = aliases.get(normalized)
        if candidate:
            current = candidate
            found.setdefault(current, [])
        elif current and line:
            found[current].append(line)
    return found
