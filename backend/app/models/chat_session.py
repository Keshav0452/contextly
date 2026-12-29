import uuid

from datetime import datetime

from sqlalchemy import (
    String,
    ForeignKey,
    DateTime,
    func
)

from sqlalchemy.orm import (
    Mapped,
    mapped_column,
    relationship
)

from app.core.database import Base


class ChatSession(Base):

    __tablename__ = "chat_sessions"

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

    title: Mapped[str] = mapped_column(
        String(255),
        default="New Conversation"
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now()
    )

    knowledge_base: Mapped["KnowledgeBase"] = relationship(
        back_populates="chat_sessions"
    )

    messages: Mapped[list["Message"]] = relationship(
        back_populates="session",
        cascade="all, delete-orphan",
        passive_deletes=True
    )