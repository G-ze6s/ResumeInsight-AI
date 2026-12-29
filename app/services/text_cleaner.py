"""Small text normalization helpers used after document extraction."""

import re


def clean_text(text: str) -> str:
    """Normalize whitespace while retaining line and section boundaries.

    Repeated spaces and tabs within a line become one space. Empty lines are
    removed, but individual non-empty lines remain separate for later section
    detection.
    """
    normalized_lines = []
    for line in text.replace("\r\n", "\n").replace("\r", "\n").split("\n"):
        cleaned_line = re.sub(r"[\t\f\v ]+", " ", line).strip()
        if cleaned_line:
            normalized_lines.append(cleaned_line)
    return "\n".join(normalized_lines)
