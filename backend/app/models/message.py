import uuid

from enum import Enum

from datetime import datetime

from sqlalchemy import (
    Text,
    ForeignKey,
    DateTime,
    Enum as SQLEnum,
    func
)

from sqlalchemy.orm import (
    Mapped,
    mapped_column,
    relationship
)

from app.core.database import Base


class MessageRole(str, Enum):

    HUMAN = "human"
    AI = "ai"


class Message(Base):

    __tablename__ = "messages"

    id: Mapped[uuid.UUID] = mapped_column(
        primary_key=True,
        default=uuid.uuid4
    )

    session_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey(
            "chat_sessions.id",
            ondelete="CASCADE"
        ),
        index=True
    )

    role: Mapped[MessageRole] = mapped_column(
        SQLEnum(
            MessageRole,
            name="message_role",
            values_callable=lambda enum: [
                item.value for item in enum
            ]
        )
    )

    content: Mapped[str] = mapped_column(
        Text
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now()
    )

    session: Mapped["ChatSession"] = relationship(
        back_populates="messages"
    )

    citations: Mapped[list["MessageCitation"]] = relationship(
        back_populates="message",
        cascade="all, delete-orphan",
        passive_deletes=True
    )