from fastapi import APIRouter

from app.schemas.demo import (
    DemoChatRequest,
    DemoChatResponse,
    DemoDocumentResponse
)

from app.services.demo_service import (
    get_demo_documents,
    demo_chat
)


router = APIRouter(
    prefix="/demo",
    tags=["Public Demo"]
)


@router.get(
    "/documents",
    response_model=list[DemoDocumentResponse]
)
def list_documents():

    return get_demo_documents()


@router.post(
    "/chat",
    response_model=DemoChatResponse
)
def chat(request: DemoChatRequest):

    return demo_chat(
        question=request.question
    )