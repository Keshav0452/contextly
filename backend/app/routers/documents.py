import uuid
from fastapi import BackgroundTasks
from app.services.indexing_service import process_document

from fastapi import Response

from app.services.document_service import delete_document, replace_document

from fastapi import APIRouter, Depends, UploadFile, File, Query, status

from sqlalchemy.orm import Session

from app.core.database import get_db

from app.dependencies.auth import get_current_user

from app.models.user import User

from app.schemas.document import (
    DocumentResponse,
    DocumentListResponse,
    DocumentStatusResponse,
)

from app.services.document_service import upload_document, get_document, list_documents

router = APIRouter(tags=["Documents"])


@router.post(
    "/knowledge-bases/{knowledge_base_id}/documents",
    response_model=DocumentResponse,
    status_code=status.HTTP_201_CREATED,
)
def upload(
    knowledge_base_id: uuid.UUID,
    background_tasks: BackgroundTasks,
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):

    document = upload_document(
        db=db, user_id=current_user.id, knowledge_base_id=knowledge_base_id, file=file
    )

    background_tasks.add_task(process_document, document.id)

    return document


@router.get(
    "/knowledge-bases/{knowledge_base_id}/documents",
    response_model=DocumentListResponse,
)
def list_all(
    knowledge_base_id: uuid.UUID,
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=10, ge=1, le=100),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):

    return list_documents(
        db=db,
        user_id=current_user.id,
        knowledge_base_id=knowledge_base_id,
        page=page,
        page_size=page_size,
    )


@router.get("/documents/{document_id}", response_model=DocumentResponse)
def get_one(
    document_id: uuid.UUID,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):

    return get_document(db, current_user.id, document_id)


@router.get("/documents/{document_id}/status", response_model=DocumentStatusResponse)
def get_status(
    document_id: uuid.UUID,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):

    return get_document(db, current_user.id, document_id)


@router.delete("/documents/{document_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_one(
    document_id: uuid.UUID,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):

    delete_document(db=db, user_id=current_user.id, document_id=document_id)

    return Response(status_code=status.HTTP_204_NO_CONTENT)


@router.put("/documents/{document_id}/file", response_model=DocumentResponse)
def replace_one(
    document_id: uuid.UUID,
    background_tasks: BackgroundTasks,
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):

    document = replace_document(
        db=db, user_id=current_user.id, document_id=document_id, file=file
    )

    background_tasks.add_task(process_document, document.id)

    return document
