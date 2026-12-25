from langchain_core.documents import Document
from langchain_core.output_parsers import StrOutputParser

from langchain_core.runnables import (
    RunnableParallel,
    RunnablePassthrough
)

from langchain_chroma import Chroma

from llm_service import get_llm
from retriever import get_retriever
from prompts import RAG_PROMPT

from citation_service import (
    build_sources,
    extract_citation_ids
)


def format_documents(documents: list[Document]) -> str:

    formatted_documents = []

    for index, document in enumerate(documents, start=1):

        source = document.metadata.get("source", "Unknown")

        page = document.metadata.get("page", "Unknown")

        content = document.page_content

        formatted_document = (
            f"Reference: [{index}]\n"
            f"Source: {source}\n"
            f"Page: {page}\n"
            f"Content:\n{content}"
        )

        formatted_documents.append(formatted_document)

    return "\n\n---\n\n".join(formatted_documents)


def create_rag_chain(
    vector_store: Chroma,
    k: int = 4
):

    retriever = get_retriever(
        vector_store=vector_store,
        k=k
    )

    model = get_llm()

    parser = StrOutputParser()

    answer_chain = RAG_PROMPT | model | parser

    rag_chain = (

        RunnableParallel(
            documents=retriever,
            question=RunnablePassthrough()
        )

        | RunnablePassthrough.assign(
            context=lambda data: format_documents(
                data["documents"]
            )
        )

        | RunnablePassthrough.assign(
            answer=answer_chain
        )

        | RunnablePassthrough.assign(
            sources=lambda data: build_sources(
                data["answer"],
                data["documents"]
            )
        )
    )

    return rag_chain


def generate_answer(
    query: str,
    rag_chain
) -> dict:

    result = rag_chain.invoke(query)

    citation_ids = extract_citation_ids(
        result["answer"]
    )

    invalid_citations = [
        citation_id
        for citation_id in citation_ids
        if not 1 <= citation_id <= len(result["documents"])
    ]

    return {
        "question": result["question"],
        "answer": result["answer"],
        "sources": result["sources"],
        "invalid_citations": invalid_citations
    }