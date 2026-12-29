import uuid

from sqlalchemy import (
    String,
    Text,
    ForeignKey,
    UniqueConstraint
)

from sqlalchemy.orm import (
    Mapped,
    mapped_column,
    relationship
)

from app.core.database import Base


class MessageCitation(Base):

    __tablename__ = "message_citations"

    __table_args__ = (
        UniqueConstraint(
            "message_id",
            "citation_number"
        ),
    )

    id: Mapped[uuid.UUID] = mapped_column(
        primary_key=True,
        default=uuid.uuid4
    )

    message_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey(
            "messages.id",
            ondelete="CASCADE"
        ),
        index=True
    )

    document_id: Mapped[uuid.UUID | None] = mapped_column(
        ForeignKey(
            "documents.id",
            ondelete="SET NULL"
        ),
        nullable=True,
        index=True
    )

    citation_number: Mapped[int] = mapped_column()

    source_name: Mapped[str] = mapped_column(
        String(255)
    )

    page: Mapped[int | None] = mapped_column(
        nullable=True
    )

    source_snapshot: Mapped[str] = mapped_column(
        Text
    )

    message: Mapped["Message"] = relationship(
        back_populates="citations"
    )