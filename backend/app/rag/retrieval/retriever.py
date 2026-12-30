import uuid

from sqlalchemy import select

from sqlalchemy.orm import Session

from langchain_core.documents import Document as LCDocument

from app.models.document import Document, DocumentStatus

from app.models.knowledge_base import KnowledgeBase

from app.core.config import settings

from app.rag.vector_store import get_vector_store


def retrieve_documents(
    db: Session, user_id: uuid.UUID, knowledge_base_id: uuid.UUID, query: str
) -> list[LCDocument]:

    statement = (
        select(Document.id)
        .join(KnowledgeBase)
        .where(
            KnowledgeBase.user_id == user_id,
            Document.knowledge_base_id == knowledge_base_id,
            Document.status == DocumentStatus.READY,
        )
    )

    document_ids = [str(document_id) for document_id in db.scalars(statement).all()]

    if not document_ids:

        return []

    vector_store = get_vector_store()

    results = vector_store.similarity_search(
        query=query,
        k=settings.top_k,
        filter={
            "$and": [
                {"user_id": str(user_id)},
                {"knowledge_base_id": str(knowledge_base_id)},
                {"document_id": {"$in": document_ids}},
            ]
        },
    )

    return results
