"""Business logic for processing and retrieving PDF documents."""

from sqlalchemy.orm import Session

from app.processors.pdf_processor import extract_text_from_pdf
from app.repositories.document_repository import (
    create_document,
    get_all_documents,
    get_document_by_id,
)


def process_document(db: Session, filename: str, file_path: str, pdf_content: bytes):
    """Extract text from a PDF and save the processed document."""

    extracted_text = extract_text_from_pdf(pdf_content)

    document = create_document(
        db=db,
        filename=filename,
        filepath=file_path,
        extracted_text=extracted_text,
    )

    return document


def list_documents(
    db: Session,
    page: int,
    limit: int,
    search: str | None = None,
    status: str | None = None,
):
    """Retrieve filtered documents and calculate pagination metadata."""

    documents, total_documents = get_all_documents(db, page, limit, search, status)

    total_pages = (total_documents + limit - 1) // limit

    return {
        "documents": documents,
        "total_documents": total_documents,
        "total_pages": total_pages,
        "limit": limit,
        "current_page": page,
    }


def get_document(db: Session, document_id: int):
    """Retrieve a document by its database ID."""

    return get_document_by_id(db, document_id)
