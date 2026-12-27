from langchain_chroma import Chroma
from langchain_core.documents import Document
from langchain_core.vectorstores import VectorStoreRetriever


def search_documents(
    query: str,
    vector_store: Chroma,
    k: int = 4,
    source: str | None = None
) -> list[Document]:

    filter_dict = {"source": source} if source is not None else None
    results = vector_store.similarity_search(
        query=query,
        k=k,
        filter=filter_dict
    )

    return results


def search_documents_with_score(
    query: str,
    vector_store: Chroma,
    k: int = 4
) -> list[tuple[Document, float]]:

    results = vector_store.similarity_search_with_score(
        query=query,
        k=k
    )

    return results


def get_retriever(
    vector_store: Chroma,
    k: int = 4
) -> VectorStoreRetriever:

    retriever = vector_store.as_retriever(
        search_type="similarity",
        search_kwargs={"k": k}
    )

    return retriever