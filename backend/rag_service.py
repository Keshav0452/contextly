from langchain_core.documents import Document
from langchain_core.output_parsers import StrOutputParser
from langchain_core.runnables import RunnableLambda, RunnableParallel, RunnablePassthrough
from langchain_chroma import Chroma
from contextual_compressor import ContextualCompressor

from bm25_retriever import BM25Retriever
from citation_service import build_sources, extract_citation_ids
from config import CANDIDATE_K, RERANKER_MODEL, RERANK_CANDIDATE_K, DATA_DIR
from document_loader import load_documents
from document_processor import preprocess_documents
from hybrid_retriever import HybridRetriever
from llm_service import get_llm
from multi_query_retriever import MultiQueryRetriever
from parent_retriever import ParentDocumentRetriever
from parent_store import ParentDocumentStore
from prompts import RAG_PROMPT
from query_generator import QueryGenerator
from reranker import DocumentReranker
from retriever import get_retriever
from vector_store import get_all_documents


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
    k: int = 4,
    source: str | None = None,
):
    # 1. Fetch existing chunks
    compressor = ContextualCompressor()
    documents = get_all_documents(vector_store)

    # 2. Initialize BM25
    bm25_retriever = BM25Retriever(documents)

    # 3. Initialize hybrid retriever
    hybrid_retriever = HybridRetriever(
        vector_store=vector_store,
        bm25_retriever=bm25_retriever,
        candidate_k=CANDIDATE_K,
    )

    query_generator = QueryGenerator()

    multi_query_retriever = MultiQueryRetriever(
        hybrid_retriever=hybrid_retriever,
        query_generator=query_generator,
    )

    # 4. Convert hybrid search into a Runnable
    reranker = DocumentReranker(model_name=RERANKER_MODEL)

    def retrieve_and_rerank(query: str) -> list[Document]:
        candidates = multi_query_retriever.search(
            query=query,
            k=RERANK_CANDIDATE_K,
            source=source,
        )

        ranked_children = reranker.rerank(
            query=query,
            documents=candidates,
            k=k,
        )

        parents = parent_retriever.expand(
            ranked_children
        )

        compressed_documents = compressor.compress(
            query=query,
            documents=parents
        )


        return parents

    raw_documents = load_documents(str(DATA_DIR))

    parent_documents = preprocess_documents(raw_documents)

    parent_store = ParentDocumentStore(parent_documents)

    parent_retriever = ParentDocumentRetriever(parent_store)

    retriever = RunnableLambda(retrieve_and_rerank)

    # 5. Initialize LLM and parser
    model = get_llm()

    parser = StrOutputParser()

    answer_chain = RAG_PROMPT | model | parser

    # 6. Create RAG chain
    rag_chain = (
        RunnableParallel(
            documents=retriever,
            question=RunnablePassthrough(),
        )
        | RunnablePassthrough.assign(
            context=lambda data: format_documents(data["documents"])
        )
        | RunnablePassthrough.assign(answer=answer_chain)
        | RunnablePassthrough.assign(
            sources=lambda data: build_sources(
                data["answer"],
                data["documents"],
            )
        )
    )

    return rag_chain


def create_basic_rag_chain(
    vector_store: Chroma,
    k: int = 4
):

    retriever = vector_store.as_retriever(
        search_kwargs={"k": k}
    )

    model = get_llm()

    answer_chain = (
        RAG_PROMPT
        | model
        | StrOutputParser()
    )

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

def generate_answer(query: str, rag_chain) -> dict:

    result = rag_chain.invoke(query)

    citation_ids = extract_citation_ids(result["answer"])

    invalid_citations = [
        citation_id
        for citation_id in citation_ids
        if not 1 <= citation_id <= len(result["documents"])
    ]

    return {
        "question": result["question"],
        "answer": result["answer"],
        "sources": result["sources"],
        "invalid_citations": invalid_citations,
    }