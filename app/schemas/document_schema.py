"""Pydantic schemas for document API request and response data."""

from datetime import datetime

from pydantic import BaseModel, ConfigDict


class DocumentResponse(BaseModel):
    """Represent the basic document information returned by the API."""

    id: int
    filename: str
    filepath: str
    status: str
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


class DocumentDetailResponse(DocumentResponse):
    """Represent document details, including extracted text."""

    extracted_text: str | None = None


class DocumentsListResponse(BaseModel):
    """Represent a paginated list of documents and pagination metadata."""

    documents: list[DocumentResponse]
    total_documents: int
    total_pages: int
    current_page: int
    limit: int
