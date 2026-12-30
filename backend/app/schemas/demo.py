from pydantic import BaseModel, Field
from pydantic import BaseModel, Field, field_validator


class DemoChatRequest(BaseModel):

    question: str = Field(
        min_length=1,
        max_length=1000
    )

    @field_validator("question", mode="before")
    @classmethod
    def clean_question(cls, value):

        if isinstance(value, str):

            return value.strip()

        return value


class DemoCitation(BaseModel):

    citation_number: int

    source_name: str

    page: int

    source_snapshot: str


class DemoChatResponse(BaseModel):

    question: str

    answer: str

    citations: list[DemoCitation]


class DemoDocumentResponse(BaseModel):

    file_name: str