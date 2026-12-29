"""PDF text extraction using PyMuPDF."""

from pathlib import Path
from typing import BinaryIO, Union

import pymupdf

from app.services.text_cleaner import clean_text

PdfSource = Union[bytes, bytearray, Path, str, BinaryIO]


class ResumeExtractionError(ValueError):
    """Raised when a resume cannot provide usable text."""


def extract_pdf_text(source: PdfSource) -> str:
    """Extract and clean text from a PDF path, bytes, or binary stream.

    Scanned/image-only PDFs have no embedded text; OCR is intentionally outside
    Phase 1 and those files receive a clear error instead of an empty result.
    """
    try:
        if isinstance(source, (str, Path)):
            document = pymupdf.open(str(source))
        elif isinstance(source, (bytes, bytearray)):
            document = pymupdf.open(stream=bytes(source), filetype="pdf")
        else:
            document = pymupdf.open(stream=source.read(), filetype="pdf")
        with document:
            extracted = "\n".join(page.get_text("text") for page in document)
    except (pymupdf.FileDataError, pymupdf.EmptyFileError, OSError, RuntimeError) as exc:
        raise ResumeExtractionError(
            "Could not read this PDF. Check that the file is a valid, uncorrupted PDF."
        ) from exc

    text = clean_text(extracted)
    if not text:
        raise ResumeExtractionError(
            "No selectable text was found in this PDF. It may be empty or image-only."
        )
    return text
