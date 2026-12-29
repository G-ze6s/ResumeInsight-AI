"""DOCX text extraction using python-docx."""

from io import BytesIO
from pathlib import Path
from typing import BinaryIO, Union
from zipfile import BadZipFile

from docx import Document
from docx.opc.exceptions import PackageNotFoundError

from app.services.pdf_extractor import ResumeExtractionError
from app.services.text_cleaner import clean_text

DocxSource = Union[bytes, bytearray, Path, str, BinaryIO]


def extract_docx_text(source: DocxSource) -> str:
    """Extract paragraphs and table cells from a DOCX path or binary source."""
    try:
        if isinstance(source, (str, Path)):
            document = Document(str(source))
        elif isinstance(source, (bytes, bytearray)):
            document = Document(BytesIO(bytes(source)))
        else:
            document = Document(source)

        parts = [paragraph.text for paragraph in document.paragraphs]
        for table in document.tables:
            for row in table.rows:
                parts.append(" | ".join(cell.text for cell in row.cells))
    except (BadZipFile, PackageNotFoundError, OSError, ValueError, TypeError) as exc:
        raise ResumeExtractionError(
            "Could not read this DOCX. Check that the file is a valid, uncorrupted Word document."
        ) from exc

    text = clean_text("\n".join(parts))
    if not text:
        raise ResumeExtractionError("No text was found in this DOCX. The document may be empty.")
    return text
