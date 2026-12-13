"""PDF validation and text extraction functionality."""

import pymupdf


class PDFProcessingError(Exception):
    """Base exception for PDF processing errors."""


class InvalidPDFError(PDFProcessingError):
    """Raised when the uploaded file is not a valid PDF."""


class BlankPDFError(PDFProcessingError):
    """Raised when the PDF has no extractable text."""


class PasswordProtectedPDFError(PDFProcessingError):
    """Raised when the PDF requires a password."""


def extract_text_from_pdf(pdf_content: bytes) -> str:
    """Extract text from a PDF and handle invalid or unsupported documents."""

    pdf_document = None

    try:
        # Open PDF directly from memory.
        pdf_document = pymupdf.open(stream=pdf_content, filetype="pdf")

        if pdf_document.needs_pass:
            raise PasswordProtectedPDFError("Password-protected PDFs are not supported.")

        if pdf_document.page_count == 0:
            raise BlankPDFError("PDF contains no pages.")

        extracted_text = []

        for page in pdf_document:
            page_text = page.get_text("text")

            if page_text.strip():
                extracted_text.append(page_text)

        final_text = "\n".join(extracted_text).strip()

        if not final_text:
            raise BlankPDFError("PDF contains no extractable text.")

        return final_text

    except PDFProcessingError:
        raise

    except Exception as exc:
        raise InvalidPDFError("Invalid or corrupted PDF file.") from exc

    finally:
        if pdf_document is not None:
            pdf_document.close()
