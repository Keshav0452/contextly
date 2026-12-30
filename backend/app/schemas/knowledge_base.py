import uuid

from datetime import datetime

from pydantic import BaseModel, Field, ConfigDict, field_validator


class KnowledgeBaseCreate(BaseModel):

    name: str = Field(min_length=1, max_length=150)

    description: str | None = Field(default=None, max_length=2000)

    @field_validator("name", mode="before")
    @classmethod
    def clean_name(cls, value):

        if isinstance(value, str):
            return value.strip()

        return value


class KnowledgeBaseUpdate(BaseModel):

    name: str | None = Field(default=None, min_length=1, max_length=150)

    description: str | None = Field(default=None, max_length=2000)

    @field_validator("name", mode="before")
    @classmethod
    def validate_name(cls, value):

        if value is None:
            raise ValueError("Name cannot be null")

        if isinstance(value, str):
            return value.strip()

        return value


class KnowledgeBaseResponse(BaseModel):

    id: uuid.UUID

    name: str

    description: str | None

    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


class KnowledgeBaseListResponse(BaseModel):

    items: list[KnowledgeBaseResponse]

    total: int

    page: int

    page_size: int
