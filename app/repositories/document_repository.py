from sqlalchemy.orm import Session
from app.models.document import Document
from sqlalchemy import func

def create_document(db: Session, filename: str, filepath: str, extracted_text: str):

    document = Document(
         filename=filename,
        filepath=filepath,
        extracted_text=extracted_text,
        status="processed"
        )

    db.add(document)
    db.commit()
    db.refresh(document)

    return document

def get_all_documents(db: Session, page: int, limit: int):

    offset = (page - 1) * limit

    return (
        db.query(Document)
        .order_by(Document.created_at.desc())
        .offset(offset)
        .limit(limit)
        .all()
    )

def get_total_documents(db: Session):

    return db.query(func.count(Document.id)).scalar()

def get_document_by_id(db: Session, document_id: int):

    return (
        db.query(Document)
        .filter(Document.id == document_id)
        .first()
    )
    
