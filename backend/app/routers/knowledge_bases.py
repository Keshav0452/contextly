import uuid

from fastapi import APIRouter, Depends, Query, Response, status

from sqlalchemy.orm import Session

from app.core.database import get_db

from app.dependencies.auth import get_current_user

from app.models.user import User

from app.schemas.knowledge_base import (
    KnowledgeBaseCreate,
    KnowledgeBaseUpdate,
    KnowledgeBaseResponse,
    KnowledgeBaseListResponse,
)

from app.services.knowledge_base_service import (
    create_knowledge_base,
    get_knowledge_base,
    list_knowledge_bases,
    update_knowledge_base,
    delete_knowledge_base,
)

router = APIRouter(prefix="/knowledge-bases", tags=["Knowledge Bases"])


@router.post(
    "", response_model=KnowledgeBaseResponse, status_code=status.HTTP_201_CREATED
)
def create(
    request: KnowledgeBaseCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):

    return create_knowledge_base(db, current_user.id, request)


@router.get("", response_model=KnowledgeBaseListResponse)
def list_all(
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=10, ge=1, le=100),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):

    return list_knowledge_bases(db, current_user.id, page, page_size)


@router.get("/{knowledge_base_id}", response_model=KnowledgeBaseResponse)
def get_one(
    knowledge_base_id: uuid.UUID,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):

    return get_knowledge_base(db, current_user.id, knowledge_base_id)


@router.patch("/{knowledge_base_id}", response_model=KnowledgeBaseResponse)
def update(
    knowledge_base_id: uuid.UUID,
    request: KnowledgeBaseUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):

    return update_knowledge_base(db, current_user.id, knowledge_base_id, request)


@router.delete("/{knowledge_base_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete(
    knowledge_base_id: uuid.UUID,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):

    delete_knowledge_base(db, current_user.id, knowledge_base_id)

    return Response(status_code=status.HTTP_204_NO_CONTENT)
