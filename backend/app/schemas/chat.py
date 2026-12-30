import uuid

from datetime import datetime

from pydantic import BaseModel, Field, ConfigDict

from app.models.message import MessageRole

from pydantic import field_validator


class ChatSessionCreate(BaseModel):

    knowledge_base_id: uuid.UUID

    title: str = Field(default="New Conversation", min_length=1, max_length=255)


class ChatSessionUpdate(BaseModel):

    title: str = Field(min_length=1, max_length=255)


class ChatMessageCreate(BaseModel):

    content: str = Field(
        min_length=1,
        max_length=4000
    )

    @field_validator("content", mode="before")
    @classmethod
    def clean_content(cls, value):

        if isinstance(value, str):

            return value.strip()

        return value


class ChatSessionResponse(BaseModel):

    id: uuid.UUID

    knowledge_base_id: uuid.UUID

    title: str

    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


class ChatMessageCreate(BaseModel):

    content: str = Field(min_length=1, max_length=4000)


class CitationResponse(BaseModel):

    citation_number: int

    document_id: uuid.UUID | None

    source_name: str

    page: int

    source_snapshot: str

    model_config = ConfigDict(from_attributes=True)


class ChatMessageResponse(BaseModel):

    id: uuid.UUID

    session_id: uuid.UUID

    role: MessageRole

    content: str

    created_at: datetime

    citations: list[CitationResponse] = Field(default_factory=list)

    model_config = ConfigDict(from_attributes=True)


class ChatResponse(BaseModel):

    session_id: uuid.UUID

    user_message: ChatMessageResponse

    ai_message: ChatMessageResponse
