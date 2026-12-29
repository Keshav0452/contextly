import uuid

from enum import Enum

from datetime import datetime

from sqlalchemy import (
    String,
    Text,
    ForeignKey,
    DateTime,
    BigInteger,
    Enum as SQLEnum,
    func
)

from sqlalchemy.orm import (
    Mapped,
    mapped_column,
    relationship
)

from app.core.database import Base


class DocumentStatus(str, Enum):

    PENDING = "pending"
    PROCESSING = "processing"
    READY = "ready"
    FAILED = "failed"


class Document(Base):

    __tablename__ = "documents"

    id: Mapped[uuid.UUID] = mapped_column(
        primary_key=True,
        default=uuid.uuid4
    )

    knowledge_base_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey(
            "knowledge_bases.id",
            ondelete="CASCADE"
        ),
        index=True
    )

    file_name: Mapped[str] = mapped_column(
        String(255)
    )

    file_path: Mapped[str] = mapped_column(
        Text
    )

    file_type: Mapped[str] = mapped_column(
        String(20)
    )

    file_size: Mapped[int] = mapped_column(
        BigInteger
    )

    status: Mapped[DocumentStatus] = mapped_column(
        SQLEnum(
            DocumentStatus,
            name="document_status",
            values_callable=lambda enum: [
                item.value for item in enum
            ]
        ),
        default=DocumentStatus.PENDING
    )

    chunk_count: Mapped[int] = mapped_column(
        default=0
    )

    error_message: Mapped[str | None] = mapped_column(
        Text,
        nullable=True
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now()
    )

    knowledge_base: Mapped["KnowledgeBase"] = relationship(
        back_populates="documents"
    )