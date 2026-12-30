import uuid

from datetime import datetime

from pydantic import BaseModel, ConfigDict

from app.models.document import DocumentStatus


class DocumentResponse(BaseModel):

    id: uuid.UUID

    knowledge_base_id: uuid.UUID

    file_name: str

    file_type: str

    file_size: int

    status: DocumentStatus

    chunk_count: int

    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


class DocumentStatusResponse(BaseModel):

    id: uuid.UUID

    status: DocumentStatus

    chunk_count: int

    error_message: str | None

    model_config = ConfigDict(from_attributes=True)


class DocumentListResponse(BaseModel):

    items: list[DocumentResponse]

    total: int

    page: int

    page_size: int
