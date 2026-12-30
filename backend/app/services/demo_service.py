from fastapi import HTTPException

from app.core.config import settings

from app.rag.vector_store import (
    get_demo_vector_store
)

from app.rag.generation.rag_service import (
    generate_answer
)

from app.rag.generation.citation_service import (
    extract_citation_numbers
)

from app.schemas.demo import (
    DemoChatResponse,
    DemoCitation,
    DemoDocumentResponse
)


def check_demo_enabled() -> None:

    if not settings.demo_enabled:

        raise HTTPException(
            status_code=503,
            detail="Public demo is unavailable"
        )


def get_demo_documents() -> list[DemoDocumentResponse]:

    check_demo_enabled()

    store = get_demo_vector_store()

    result = store.get(
        include=["metadatas"]
    )

    file_names = sorted({
        metadata["source"]
        for metadata in result["metadatas"] or []
        if metadata and "source" in metadata
    })

    return [
        DemoDocumentResponse(file_name=name)
        for name in file_names
    ]


def demo_chat(question: str) -> DemoChatResponse:

    check_demo_enabled()

    question = question.strip()

    if not question:

        raise HTTPException(
            status_code=422,
            detail="Question cannot be empty"
        )

    store = get_demo_vector_store()

    documents = store.similarity_search(
        query=question,
        k=settings.top_k
    )

    answer = generate_answer(
        question=question,
        documents=documents
    )

    citation_numbers = extract_citation_numbers(
        answer
    )

    citations = []

    for number in citation_numbers:

        if not 1 <= number <= len(documents):
            continue

        document = documents[number - 1]

        citations.append(
            DemoCitation(
                citation_number=number,
                source_name=document.metadata["source"],
                page=document.metadata["page"],
                source_snapshot=document.page_content
            )
        )

    return DemoChatResponse(
        question=question,
        answer=answer,
        citations=citations
    )