import uuid
import logging

from collections.abc import Iterator

from fastapi import HTTPException

from sqlalchemy import select
from sqlalchemy.orm import Session, selectinload

from langchain_core.messages import HumanMessage, AIMessage, BaseMessage

from app.core.config import settings
from app.core.database import SessionLocal

from app.models.chat_session import ChatSession
from app.models.knowledge_base import KnowledgeBase
from app.models.message import Message, MessageRole
from app.models.message_citation import MessageCitation

from app.schemas.chat import (
    ChatSessionCreate,
    ChatSessionUpdate,
    ChatMessageCreate,
    ChatMessageResponse,
    ChatResponse,
    CitationResponse,
)

from app.services.knowledge_base_service import get_knowledge_base

from app.rag.conversation.query_rewriter import rewrite_query

from app.rag.retrieval.retriever import retrieve_documents

from app.rag.generation.rag_service import generate_answer, stream_answer

from app.rag.generation.citation_service import build_citations

from app.utils.sse import format_sse

logger = logging.getLogger(__name__)


# --------------------------------------------------
# 1. Create Chat Session
# --------------------------------------------------


def create_chat_session(
    db: Session, user_id: uuid.UUID, request: ChatSessionCreate
) -> ChatSession:

    get_knowledge_base(db, user_id, request.knowledge_base_id)

    session = ChatSession(
        knowledge_base_id=request.knowledge_base_id, title=request.title
    )

    db.add(session)
    db.commit()
    db.refresh(session)

    return session


# --------------------------------------------------
# 2. Get Chat Session
# --------------------------------------------------


def get_chat_session(
    db: Session, user_id: uuid.UUID, session_id: uuid.UUID
) -> ChatSession:

    statement = (
        select(ChatSession)
        .join(KnowledgeBase)
        .where(ChatSession.id == session_id, KnowledgeBase.user_id == user_id)
    )

    session = db.execute(statement).scalar_one_or_none()

    if session is None:

        raise HTTPException(status_code=404, detail="Chat session not found")

    return session


# --------------------------------------------------
# 3. List Chat Sessions
# --------------------------------------------------


def list_chat_sessions(
    db: Session, user_id: uuid.UUID, knowledge_base_id: uuid.UUID | None = None
) -> list[ChatSession]:

    statement = (
        select(ChatSession).join(KnowledgeBase).where(KnowledgeBase.user_id == user_id)
    )

    if knowledge_base_id is not None:

        statement = statement.where(ChatSession.knowledge_base_id == knowledge_base_id)

    statement = statement.order_by(ChatSession.created_at.desc())

    return list(db.scalars(statement).all())


# --------------------------------------------------
# 4. Update Chat Session
# --------------------------------------------------


def update_chat_session(
    db: Session, user_id: uuid.UUID, session_id: uuid.UUID, request: ChatSessionUpdate
) -> ChatSession:

    session = get_chat_session(db, user_id, session_id)

    session.title = request.title

    db.commit()
    db.refresh(session)

    return session


# --------------------------------------------------
# 5. Delete Chat Session
# --------------------------------------------------


def delete_chat_session(db: Session, user_id: uuid.UUID, session_id: uuid.UUID) -> None:

    session = get_chat_session(db, user_id, session_id)

    db.delete(session)
    db.commit()


# --------------------------------------------------
# 6. Get Complete Chat History With Citations
# --------------------------------------------------


def get_messages(
    db: Session, user_id: uuid.UUID, session_id: uuid.UUID
) -> list[Message]:

    get_chat_session(db, user_id, session_id)

    statement = (
        select(Message)
        .options(selectinload(Message.citations))
        .where(Message.session_id == session_id)
        .order_by(Message.created_at.asc(), Message.id.asc())
    )

    return list(db.scalars(statement).all())


# --------------------------------------------------
# 7. Get Recent Conversation History
# --------------------------------------------------


def get_recent_history(db: Session, session_id: uuid.UUID) -> list[BaseMessage]:

    statement = (
        select(Message)
        .where(Message.session_id == session_id)
        .order_by(Message.created_at.desc(), Message.id.desc())
        .limit(settings.max_history_messages)
    )

    messages = db.scalars(statement).all()

    history = []

    for message in reversed(messages):

        if message.role == MessageRole.HUMAN:

            history.append(HumanMessage(content=message.content))

        elif message.role == MessageRole.AI:

            history.append(AIMessage(content=message.content))

    return history


# --------------------------------------------------
# 8. Save Conversation With Citations
# --------------------------------------------------


def save_conversation(
    db: Session,
    session_id: uuid.UUID,
    question: str,
    answer: str,
    citations: list[CitationResponse],
) -> tuple[Message, Message]:

    user_message = Message(
        session_id=session_id, role=MessageRole.HUMAN, content=question
    )

    ai_message = Message(session_id=session_id, role=MessageRole.AI, content=answer)

    try:

        # Save human message

        db.add(user_message)
        db.flush()

        # Save AI message

        db.add(ai_message)
        db.flush()

        # Save supporting citations

        for citation in citations:

            citation_record = MessageCitation(
                message_id=ai_message.id,
                document_id=citation.document_id,
                citation_number=citation.citation_number,
                source_name=citation.source_name,
                page=citation.page,
                source_snapshot=citation.source_snapshot,
            )

            db.add(citation_record)

        # Commit all records together

        db.commit()

    except Exception:

        db.rollback()

        raise

    db.refresh(user_message)
    db.refresh(ai_message)

    return user_message, ai_message


# --------------------------------------------------
# 9. Send Normal Chat Message (Non-Streaming)
# --------------------------------------------------


def send_message(
    db: Session, user_id: uuid.UUID, session_id: uuid.UUID, request: ChatMessageCreate
) -> ChatResponse:

    # 1. Verify session ownership

    session = get_chat_session(db, user_id, session_id)

    knowledge_base_id = session.knowledge_base_id

    question = request.content.strip()

    if not question:

        raise HTTPException(status_code=422, detail="Question cannot be empty")

    # 2. Fetch conversation history

    history = get_recent_history(db, session_id)

    db.commit()

    # 3. Rewrite follow-up question

    rewritten_question = rewrite_query(question=question, history=history)

    # 4. Retrieve relevant documents

    documents = retrieve_documents(
        db=db,
        user_id=user_id,
        knowledge_base_id=knowledge_base_id,
        query=rewritten_question,
    )

    db.commit()

    # 5. Generate complete answer

    answer = generate_answer(question=rewritten_question, documents=documents)

    # 6. Extract supporting citations

    citations = build_citations(answer=answer, documents=documents)

    # 7. Revalidate session ownership

    get_chat_session(db, user_id, session_id)

    # 8. Save conversation and citations

    user_message, ai_message = save_conversation(
        db=db,
        session_id=session_id,
        question=question,
        answer=answer,
        citations=citations,
    )

    # 9. Return complete response

    return ChatResponse(
        session_id=session_id,
        user_message=ChatMessageResponse.model_validate(user_message),
        ai_message=ChatMessageResponse.model_validate(ai_message),
    )


# --------------------------------------------------
# 10. Stream Chat Message Using SSE
# --------------------------------------------------


def stream_message(
    user_id: uuid.UUID, session_id: uuid.UUID, question: str
) -> Iterator[str]:

    try:

        # 1. Verify session and fetch history

        with SessionLocal() as db:

            session = get_chat_session(db, user_id, session_id)

            knowledge_base_id = session.knowledge_base_id

            history = get_recent_history(db, session_id)

        # 2. Rewrite question

        rewritten_question = rewrite_query(question=question, history=history)

        # 3. Retrieve relevant documents

        with SessionLocal() as db:

            documents = retrieve_documents(
                db=db,
                user_id=user_id,
                knowledge_base_id=knowledge_base_id,
                query=rewritten_question,
            )

        # 4. Generate streaming answer

        answer_parts = []

        for chunk in stream_answer(question=rewritten_question, documents=documents):

            answer_parts.append(chunk)

            yield format_sse(event="token", data={"content": chunk})

        # 5. Combine all answer chunks

        answer = "".join(answer_parts)

        # 6. Extract supporting citations

        citations = build_citations(answer=answer, documents=documents)

        # 7. Save conversation and citations

        with SessionLocal() as db:

            get_chat_session(db, user_id, session_id)

            user_message, ai_message = save_conversation(
                db=db,
                session_id=session_id,
                question=question,
                answer=answer,
                citations=citations,
            )

            user_message_id = str(user_message.id)

            ai_message_id = str(ai_message.id)

        # 8. Send citations to frontend

        yield format_sse(
            event="citations",
            data={
                "citations": [
                    citation.model_dump(mode="json") for citation in citations
                ]
            },
        )

        # 9. Send completion event

        yield format_sse(
            event="done",
            data={
                "session_id": str(session_id),
                "user_message_id": user_message_id,
                "ai_message_id": ai_message_id,
            },
        )

    except Exception:

        logger.exception("Streaming chat failed: %s", session_id)

        yield format_sse(
            event="error", data={"message": ("Failed to generate or save response")}
        )
