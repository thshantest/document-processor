"""API routes for document management."""

import logging
from pathlib import Path
from uuid import uuid4

from fastapi import APIRouter, Depends, File, HTTPException, Query, UploadFile
from sqlalchemy.orm import Session

from app.db.database import get_db
from app.processors.pdf_processor import PDFProcessingError
from app.schemas.document_schema import DocumentDetailResponse, DocumentsListResponse
from app.services.document_service import get_document, list_documents, process_document

router = APIRouter(prefix="/documents", tags=["Documents"])

BASE_DIR = Path(__file__).resolve().parents[3]

UPLOAD_DIR = BASE_DIR / "uploads"
UPLOAD_DIR.mkdir(parents=True, exist_ok=True)
MAX_FILE_SIZE = 10 * 1024 * 1024  # 10 MB

logger = logging.getLogger(__name__)


def cleanup_uploaded_file(file_path: Path | None):
    """Cleanup file memory if upload failed"""
    if file_path is None:
        return

    try:
        file_path.unlink(missing_ok=True)

    except OSError:
        logger.exception("Could not delete uploaded file: %s", file_path)


@router.get("/", response_model=DocumentsListResponse)
async def get_all_docs(
    page: int = Query(default=1, ge=1),
    limit: int = Query(default=10, ge=1, le=100),
    search: str | None = Query(default=None, min_length=3),
    status: str | None = Query(default=None),
    db: Session = Depends(get_db),
):
    """Retrieve documents with optional search and pagination."""
    return list_documents(db, page, limit, search, status)


@router.get("/{document_id}", response_model=DocumentDetailResponse)
def get_document_by_id(document_id: int, db: Session = Depends(get_db)):
    """Retrieve document by id"""
    document = get_document(db, document_id)

    if not document:
        raise HTTPException(status_code=404, detail="Document not found!")

    return document


@router.post("/upload")
async def upload_document(file: UploadFile = File(...), db: Session = Depends(get_db)):
    """Upload document and save to database"""
    file_path = None
    try:
        # 1. Validate file extension
        if not file.filename or Path(file.filename).suffix.lower() != ".pdf":
            raise HTTPException(status_code=400, detail="Only PDF files are allowed")

        # 2. Read only up to the permitted size plus one byte
        content = await file.read(MAX_FILE_SIZE + 1)

        # 3. Validate file size
        if len(content) > MAX_FILE_SIZE:
            raise HTTPException(status_code=413, detail="File size exceeds the 10 MB limit")

        # 4. Validate empty file
        if not content:
            raise HTTPException(status_code=400, detail="Uploaded file is empty")

        # 5. Generate unique filename
        unique_filename = f"{uuid4()}.pdf"
        file_path = UPLOAD_DIR / unique_filename

        # 6. Save uploaded file
        file_path.write_bytes(content)

        # 7. Process PDF and save database record
        document = process_document(
            db=db, filename=file.filename, file_path=str(file_path), pdf_content=content
        )

        return {
            "message": "Document uploaded and processed successfully",
            "document_id": document.id,
            "filename": document.filename,
            "status": document.status,
            "extracted_text": document.extracted_text,
        }

    except HTTPException:
        raise

    except PDFProcessingError as exc:
        cleanup_uploaded_file(file_path)

        raise HTTPException(status_code=400, detail=str(exc)) from exc

    except Exception as exc:
        cleanup_uploaded_file(file_path)

        db.rollback()

        logger.exception("Unexpected document processing error")

        raise HTTPException(status_code=500, detail="Document processing failed") from exc

    finally:
        await file.close()
