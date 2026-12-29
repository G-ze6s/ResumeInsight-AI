"""Synthetic document tests for Phase 1 extraction and cleanup."""

from io import BytesIO

import pymupdf
import pytest
from docx import Document

from app.services.docx_extractor import extract_docx_text
from app.services.pdf_extractor import ResumeExtractionError, extract_pdf_text
from app.services.text_cleaner import clean_text


def make_pdf(text: str) -> bytes:
    buffer = BytesIO()
    document = pymupdf.open()
    page = document.new_page()
    page.insert_text((72, 72), text)
    document.save(buffer)
    document.close()
    return buffer.getvalue()


def make_docx() -> bytes:
    buffer = BytesIO()
    document = Document()
    document.add_heading("Experience", level=1)
    document.add_paragraph("Built Python tools for data processing.")
    table = document.add_table(rows=1, cols=2)
    table.cell(0, 0).text = "Education"
    table.cell(0, 1).text = "Computer Science"
    document.save(buffer)
    return buffer.getvalue()


def test_extract_pdf_from_bytes_and_clean_text() -> None:
    result = extract_pdf_text(make_pdf("Experience   \nPython developer"))
    assert "Experience" in result
    assert "Python developer" in result


def test_extract_docx_paragraphs_and_table_cells() -> None:
    result = extract_docx_text(make_docx())
    assert "Built Python tools" in result
    assert "Education | Computer Science" in result


def test_empty_pdf_has_understandable_error() -> None:
    empty_pdf = BytesIO()
    document = pymupdf.open()
    document.new_page()
    document.save(empty_pdf)
    document.close()
    with pytest.raises(ResumeExtractionError, match="No selectable text"):
        extract_pdf_text(empty_pdf.getvalue())


def test_empty_docx_has_understandable_error() -> None:
    buffer = BytesIO()
    Document().save(buffer)
    with pytest.raises(ResumeExtractionError, match="No text was found"):
        extract_docx_text(buffer.getvalue())


def test_invalid_files_have_understandable_error() -> None:
    with pytest.raises(ResumeExtractionError, match="valid, uncorrupted PDF"):
        extract_pdf_text(b"not a PDF")
    with pytest.raises(ResumeExtractionError, match="valid, uncorrupted Word"):
        extract_docx_text(b"not a DOCX")


def test_clean_text_preserves_nonempty_lines() -> None:
    assert clean_text("  Skills\r\n\r\nPython\t  SQL  ") == "Skills\nPython SQL"
