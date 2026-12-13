"""Unit tests for PDF text extraction and validation."""

import pymupdf
import pytest

from app.processors.pdf_processor import (
    BlankPDFError,
    InvalidPDFError,
    PasswordProtectedPDFError,
    extract_text_from_pdf,
)


def create_pdf(text: str = "") -> bytes:
    """Generate a PDF in memory for testing."""

    document = pymupdf.open()

    page = document.new_page()

    if text:
        page.insert_text((50, 50), text)

    pdf_content = document.tobytes()
    document.close()

    return pdf_content


def test_extract_text_from_validpdf():
    """Verify text extraction from a valid PDF."""

    pdf_content = create_pdf("Hello from Pytest")

    extracted_text = extract_text_from_pdf(pdf_content)

    assert extracted_text == "Hello from Pytest"


def test_extract_text_from_blankpdf():
    """Verify that a blank PDF raises BlankPDFError."""

    pdf_content = create_pdf()

    with pytest.raises(BlankPDFError):
        extract_text_from_pdf(pdf_content)


def test_extract_text_from_invalidpdf():
    """Verify that a corrupted PDF raises InvalidPDFError."""
    pdf_content = b"This is a invalid pdf doc"

    with pytest.raises(InvalidPDFError):
        extract_text_from_pdf(pdf_content)


def test_extract_text_from_invalid_content():
    """Verify that invalid file content raises InvalidPDFError."""
    pdf_content = b"Invalid document content"

    with pytest.raises(InvalidPDFError):
        extract_text_from_pdf(pdf_content)


def test_extract_text_from_protectedpdf():
    """Verify that password-protected PDFs raise PasswordProtectedPDFError."""
    document = pymupdf.open()
    document.new_page()

    pdf_content = document.tobytes(
        encryption=pymupdf.PDF_ENCRYPT_AES_256,
        owner_pw="owner123",
        user_pw="user123",
    )

    document.close()

    with pytest.raises(PasswordProtectedPDFError):
        extract_text_from_pdf(pdf_content)
