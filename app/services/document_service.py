from sqlalchemy.orm import Session
from app.repositories.document_repository import create_document, get_all_documents, get_document_by_id, get_total_documents
from app.processors.pdf_processor import extract_text_from_pdf


def process_document(
    db: Session,
    filename: str,
    file_path: str,
    pdf_content: bytes
):
    extracted_text = extract_text_from_pdf(pdf_content)

    document = create_document(
        db=db,
        filename=filename,
        filepath=file_path,
        extracted_text=extracted_text
    )

    return document

def list_documents(db: Session, page: int, limit: int):

    documents_list =  get_all_documents(db, page, limit)

    total_docs = get_total_documents(db)
    total_pages = (total_docs + limit - 1) // limit

    return{
       "documents": documents_list,
       "total_documents": total_docs,
       "total_pages": total_pages,
       "limit": limit,
       "current_page": page
    }

def get_document(db: Session, document_id: int):
    
    return get_document_by_id(db, document_id)