"""Database operations for managing processed PDF documents."""

from sqlalchemy import func, or_
from sqlalchemy.orm import Session

from app.models.document import Document


def create_document(db: Session, filename: str, filepath: str, extracted_text: str):
    """Create and persist a new processed PDF document."""

    document = Document(
        filename=filename,
        filepath=filepath,
        extracted_text=extracted_text,
        status="processed",
    )

    db.add(document)
    db.commit()
    db.refresh(document)

    return document


def get_all_documents(
    db: Session,
    page: int,
    limit: int,
    search: str | None = None,
    status: str | None = None,
):
    """Retrieve documents with optional search, status filtering, and pagination."""

    query = db.query(Document)

    if search:
        search_pattern = f"%{search}%"

        query = query.filter(
            or_(
                Document.filename.ilike(search_pattern),
                Document.extracted_text.ilike(search_pattern),
            )
        )

    if status:
        query = query.filter(Document.status == status)

    total_documents = query.count()
    offset = (page - 1) * limit

    documents = (
        query.order_by(Document.created_at.desc(), Document.id.desc())
        .offset(offset)
        .limit(limit)
        .all()
    )

    return documents, total_documents


def get_total_documents(db: Session):
    """Return the total number of documents stored in the database."""

    return db.query(func.count(Document.id)).scalar()


def get_document_by_id(db: Session, document_id: int):
    """Retrieve a document using its ID."""

    return db.query(Document).filter(Document.id == document_id).first()
