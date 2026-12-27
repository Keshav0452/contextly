from langchain_core.documents import Document
from langchain_chroma import Chroma

from bm25_retriever import BM25Retriever
from retriever import search_documents
from rrf import reciprocal_rank_fusion


class HybridRetriever:

    def __init__(
        self,
        vector_store: Chroma,
        bm25_retriever: BM25Retriever,
        candidate_k: int = 10
    ):

        self.vector_store = vector_store
        self.bm25_retriever = bm25_retriever
        self.candidate_k = candidate_k


    def search(
        self,
        query: str,
        k: int = 4,
        source: str | None = None
    ) -> list[Document]:

        if not query.strip() or k <= 0:
            return []

        semantic_results = search_documents(
            query=query,
            vector_store=self.vector_store,
            k=self.candidate_k,
            source=source
        )

        bm25_results = self.bm25_retriever.search(
            query=query,
            k=self.candidate_k,
            source=source
        )

        results = reciprocal_rank_fusion(
            ranked_lists=[
                semantic_results,
                bm25_results
            ],
            top_k=k
        )

        return results