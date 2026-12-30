import uuid

from pathlib import Path

import logging

from app.rag.vector_store import delete_document_vectors

logger = logging.getLogger(__name__)

from fastapi import UploadFile, HTTPException

from sqlalchemy import select, func

from sqlalchemy.orm import Session

from app.models.document import Document, DocumentStatus

from app.models.knowledge_base import KnowledgeBase

from app.services.knowledge_base_service import get_knowledge_base

from app.services.storage_service import save_pdf, delete_stored_file


def upload_document(
    db: Session, user_id: uuid.UUID, knowledge_base_id: uuid.UUID, file: UploadFile
) -> Document:

    get_knowledge_base(db, user_id, knowledge_base_id)

    document_id = uuid.uuid4()

    file_name = Path((file.filename or "document.pdf").replace("\\", "/")).name

    if len(file_name) > 255:

        raise HTTPException(status_code=422, detail="Filename is too long")

    file_path, file_size = save_pdf(
        file=file,
        user_id=user_id,
        knowledge_base_id=knowledge_base_id,
        document_id=document_id,
    )

    document = Document(
        id=document_id,
        knowledge_base_id=knowledge_base_id,
        file_name=file_name,
        file_path=file_path,
        file_type="pdf",
        file_size=file_size,
        status=DocumentStatus.PENDING,
        chunk_count=0,
    )

    try:

        db.add(document)

        db.commit()

    except Exception:

        db.rollback()

        delete_stored_file(file_path)

        raise

    db.refresh(document)

    return document


def get_document(db: Session, user_id: uuid.UUID, document_id: uuid.UUID) -> Document:

    statement = (
        select(Document)
        .join(KnowledgeBase)
        .where(Document.id == document_id, KnowledgeBase.user_id == user_id)
    )

    document = db.execute(statement).scalar_one_or_none()

    if document is None:

        raise HTTPException(status_code=404, detail="Document not found")

    return document


def list_documents(
    db: Session,
    user_id: uuid.UUID,
    knowledge_base_id: uuid.UUID,
    page: int = 1,
    page_size: int = 10,
) -> dict:

    get_knowledge_base(db, user_id, knowledge_base_id)

    offset = (page - 1) * page_size

    statement = (
        select(Document)
        .where(Document.knowledge_base_id == knowledge_base_id)
        .order_by(Document.created_at.desc(), Document.id.desc())
        .offset(offset)
        .limit(page_size)
    )

    items = db.scalars(statement).all()

    count_statement = select(func.count(Document.id)).where(
        Document.knowledge_base_id == knowledge_base_id
    )

    total = db.execute(count_statement).scalar_one()

    return {"items": items, "total": total, "page": page, "page_size": page_size}


def get_document_for_update(
    db: Session, user_id: uuid.UUID, document_id: uuid.UUID
) -> Document:

    statement = (
        select(Document)
        .join(KnowledgeBase)
        .where(Document.id == document_id, KnowledgeBase.user_id == user_id)
        .with_for_update(of=Document)
    )

    document = db.execute(statement).scalar_one_or_none()

    if document is None:

        raise HTTPException(status_code=404, detail="Document not found")

    if document.status in (DocumentStatus.PENDING, DocumentStatus.PROCESSING):

        raise HTTPException(status_code=409, detail="Document indexing is in progress")

    return document


def cleanup_file(file_path: str) -> None:

    try:

        delete_stored_file(file_path)

    except Exception:

        logger.exception("File cleanup failed")


def delete_document(db: Session, user_id: uuid.UUID, document_id: uuid.UUID) -> None:

    document = get_document_for_update(db=db, user_id=user_id, document_id=document_id)

    file_path = document.file_path

    try:

        # Delete vectors from ChromaDB

        delete_document_vectors(document.id)

        # Delete PostgreSQL record

        db.delete(document)

        db.commit()

    except Exception:

        db.rollback()

        document = db.get(Document, document_id)

        if document is not None:

            document.status = DocumentStatus.FAILED
            document.chunk_count = 0
            document.error_message = "Deletion failed"

            db.commit()

        logger.exception("Document deletion failed")

        raise HTTPException(status_code=500, detail="Document deletion failed")

    # Delete original PDF after database commit

    cleanup_file(file_path)


def replace_document(
    db: Session, user_id: uuid.UUID, document_id: uuid.UUID, file: UploadFile
) -> Document:

    document = get_document_for_update(db=db, user_id=user_id, document_id=document_id)

    old_file_path = document.file_path

    file_name = Path((file.filename or "document.pdf").replace("\\", "/")).name

    if len(file_name) > 255:

        raise HTTPException(status_code=422, detail="Filename is too long")

    # Save new PDF using a unique storage filename

    new_file_path, file_size = save_pdf(
        file=file,
        user_id=user_id,
        knowledge_base_id=document.knowledge_base_id,
        document_id=uuid.uuid4(),
    )

    try:

        # Remove old indexed content

        delete_document_vectors(document.id)

        # Update existing database record

        document.file_name = file_name

        document.file_path = new_file_path

        document.file_size = file_size

        document.file_type = "pdf"

        document.status = DocumentStatus.PENDING

        document.chunk_count = 0

        document.error_message = None

        db.commit()

    except Exception:

        db.rollback()

        cleanup_file(new_file_path)

        document = db.get(Document, document_id)

        if document is not None:

            document.status = DocumentStatus.FAILED

            document.chunk_count = 0

            document.error_message = "Replacement failed"

            db.commit()

        logger.exception("Document replacement failed")

        raise HTTPException(status_code=500, detail="Document replacement failed")

    # Remove old PDF

    cleanup_file(old_file_path)

    db.refresh(document)

    return document
