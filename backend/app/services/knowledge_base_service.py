import uuid

from fastapi import HTTPException, status

from sqlalchemy import select, func

from sqlalchemy.orm import Session

from app.models.knowledge_base import KnowledgeBase

from app.schemas.knowledge_base import KnowledgeBaseCreate, KnowledgeBaseUpdate


def create_knowledge_base(
    db: Session, user_id: uuid.UUID, request: KnowledgeBaseCreate
) -> KnowledgeBase:

    knowledge_base = KnowledgeBase(
        user_id=user_id, name=request.name, description=request.description
    )

    db.add(knowledge_base)

    db.commit()

    db.refresh(knowledge_base)

    return knowledge_base


def get_knowledge_base(
    db: Session, user_id: uuid.UUID, knowledge_base_id: uuid.UUID
) -> KnowledgeBase:

    statement = select(KnowledgeBase).where(
        KnowledgeBase.id == knowledge_base_id, KnowledgeBase.user_id == user_id
    )

    knowledge_base = db.execute(statement).scalar_one_or_none()

    if knowledge_base is None:

        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Knowledge base not found"
        )

    return knowledge_base


def list_knowledge_bases(
    db: Session, user_id: uuid.UUID, page: int = 1, page_size: int = 10
) -> dict:

    offset = (page - 1) * page_size

    statement = (
        select(KnowledgeBase)
        .where(KnowledgeBase.user_id == user_id)
        .order_by(KnowledgeBase.created_at.desc(), KnowledgeBase.id.desc())
        .offset(offset)
        .limit(page_size)
    )

    items = db.scalars(statement).all()

    count_statement = select(func.count(KnowledgeBase.id)).where(
        KnowledgeBase.user_id == user_id
    )

    total = db.execute(count_statement).scalar_one()

    return {"items": items, "total": total, "page": page, "page_size": page_size}


def update_knowledge_base(
    db: Session,
    user_id: uuid.UUID,
    knowledge_base_id: uuid.UUID,
    request: KnowledgeBaseUpdate,
) -> KnowledgeBase:

    knowledge_base = get_knowledge_base(db, user_id, knowledge_base_id)

    update_data = request.model_dump(exclude_unset=True)

    for field, value in update_data.items():

        setattr(knowledge_base, field, value)

    db.commit()

    db.refresh(knowledge_base)

    return knowledge_base


def delete_knowledge_base(
    db: Session, user_id: uuid.UUID, knowledge_base_id: uuid.UUID
) -> None:

    knowledge_base = get_knowledge_base(db, user_id, knowledge_base_id)

    if knowledge_base.documents:

        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Remove documents before deleting knowledge base",
        )

    db.delete(knowledge_base)

    db.commit()
