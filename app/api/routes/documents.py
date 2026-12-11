import logging
from pathlib import Path
from fastapi import APIRouter, UploadFile, HTTPException, File, Depends, status, Query
from uuid import uuid4
from app.services.document_service import process_document, list_documents, get_document
from app.db.database import get_db
from sqlalchemy.orm import Session

from app.schemas.document_schema import DocumentResponse, DocumentDetailResponse,DocumentsListResponse
from app.processors.pdf_processor import PDFProcessingError

router = APIRouter(prefix="/documents", tags=["Documents"])

BASE_DIR = Path(__file__).resolve().parents[3]

UPLOAD_DIR = BASE_DIR / "uploads"
UPLOAD_DIR.mkdir(parents=True, exist_ok=True)
MAX_FILE_SIZE = 10 * 1024 * 1024  # 10 MB

logger = logging.getLogger(__name__)

def cleanup_uploaded_file(file_path: Path | None):
    if file_path is None:
        return

    try:
        file_path.unlink(missing_ok=True)

    except OSError:
        logger.exception(
            "Could not delete uploaded file: %s",
            file_path
        )

@router.get("/", response_model= DocumentsListResponse)
async def get_all_docs(page: int = Query(default=1, ge=1), limit: int = Query(default=10, ge=1, le=100), db: Session = Depends(get_db)):

    return list_documents(db, page, limit)

@router.get("/{document_id}", response_model=DocumentDetailResponse)
def get_document_by_id(document_id: int, db: Session = Depends(get_db)):

    document = get_document(db, document_id)

    if not document:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Document not found!"
        )

    return document

@router.post("/upload")
async def upload_document(file: UploadFile = File(...), db: Session = Depends(get_db)):

    file_path = None
    try:
        # 1. Validate file extension
        if not file.filename or Path(file.filename).suffix.lower() != ".pdf":
            raise HTTPException(
                status_code=400,
                detail="Only PDF files are allowed"
            )

        # 2. Read only up to the permitted size plus one byte
        content = await file.read(MAX_FILE_SIZE + 1)

        # 3. Validate file size
        if len(content) > MAX_FILE_SIZE:
            raise HTTPException(
                status_code=413,
                detail="File size exceeds the 10 MB limit"
            )

        # 4. Validate empty file
        if not content:
            raise HTTPException(
                status_code=400,
                detail="Uploaded file is empty"
            )

        # 5. Generate unique filename
        unique_filename = f"{uuid4()}.pdf"
        file_path = UPLOAD_DIR / unique_filename

        # 6. Save uploaded file
        file_path.write_bytes(content)

        # 7. Process PDF and save database record
        document = process_document(
                    db=db,
                    filename=file.filename,
                    file_path=str(file_path),
                    pdf_content=content
                )

        return {
            "message": "Document uploaded and processed successfully",
            "document_id": document.id,
            "filename": document.filename,
            "status": document.status,
            "extracted_text": document.extracted_text
        }

    except HTTPException:
        raise

    except PDFProcessingError as exc:
        cleanup_uploaded_file(file_path)

        raise HTTPException(
            status_code=400,
            detail=str(exc)
        ) from exc

    except Exception as exc:
        cleanup_uploaded_file(file_path)

        db.rollback()

        logger.exception("Unexpected document processing error")

        raise HTTPException(
            status_code=500,
            detail="Document processing failed"
        ) from exc

    finally:
        await file.close()