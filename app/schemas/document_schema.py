from datetime import datetime
from pydantic import BaseModel, ConfigDict

class DocumentResponse(BaseModel):
    id: int
    filename: str
    filepath: str
    status: str
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)

class DocumentDetailResponse(DocumentResponse):
    extracted_text: str|None = None


class DocumentsListResponse(BaseModel):
    documents: list[DocumentResponse]
    total_documents: int
    total_pages: int
    current_page: int
    limit: int