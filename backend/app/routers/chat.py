import uuid

from fastapi import APIRouter, Depends, Response, status

from sqlalchemy.orm import Session

from app.core.database import get_db

from app.dependencies.auth import get_current_user

from app.models.user import User

from fastapi import HTTPException

from fastapi.responses import StreamingResponse

from app.services.chat_service import stream_message, get_chat_session

from app.schemas.chat import (
    ChatSessionCreate,
    ChatSessionUpdate,
    ChatSessionResponse,
    ChatMessageCreate,
    ChatMessageResponse,
    ChatResponse,
)

from app.services.chat_service import (
    create_chat_session,
    list_chat_sessions,
    update_chat_session,
    delete_chat_session,
    get_messages,
    send_message,
)

router = APIRouter(prefix="/chat", tags=["Chat"])


@router.post(
    "/sessions", response_model=ChatSessionResponse, status_code=status.HTTP_201_CREATED
)
def create_session(
    request: ChatSessionCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):

    return create_chat_session(db, current_user.id, request)


@router.get("/sessions", response_model=list[ChatSessionResponse])
def list_sessions(
    knowledge_base_id: uuid.UUID | None = None,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):

    return list_chat_sessions(db, current_user.id, knowledge_base_id)


@router.patch("/sessions/{session_id}", response_model=ChatSessionResponse)
def update_session(
    session_id: uuid.UUID,
    request: ChatSessionUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):

    return update_chat_session(db, current_user.id, session_id, request)


@router.delete("/sessions/{session_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_session(
    session_id: uuid.UUID,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):

    delete_chat_session(db, current_user.id, session_id)

    return Response(status_code=204)


@router.get("/sessions/{session_id}/messages", response_model=list[ChatMessageResponse])
def list_messages(
    session_id: uuid.UUID,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):

    return get_messages(db, current_user.id, session_id)


@router.post("/sessions/{session_id}/messages", response_model=ChatResponse)
def create_message(
    session_id: uuid.UUID,
    request: ChatMessageCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):

    return send_message(db, current_user.id, session_id, request)


@router.post("/sessions/{session_id}/stream")
def stream_chat(
    session_id: uuid.UUID,
    request: ChatMessageCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):

    user_id = current_user.id

    get_chat_session(db, user_id, session_id)

    question = request.content.strip()

    if not question:

        raise HTTPException(status_code=422, detail="Question cannot be empty")

    db.commit()

    return StreamingResponse(
        stream_message(user_id=user_id, session_id=session_id, question=question),
        media_type="text/event-stream",
        headers={"Cache-Control": "no-cache", "X-Accel-Buffering": "no"},
    )
