from langchain_core.documents import Document

from query_generator import QueryGenerator
from hybrid_retriever import HybridRetriever
from rrf import reciprocal_rank_fusion


class MultiQueryRetriever:

    def __init__(
        self,
        hybrid_retriever: HybridRetriever,
        query_generator: QueryGenerator
    ):

        self.hybrid_retriever = hybrid_retriever

        self.query_generator = query_generator


    def search(
        self,
        query: str,
        k: int = 10,
        source: str | None = None
    ) -> list[Document]:

        if not query.strip() or k <= 0:
            return []

        # Generate alternative queries

        queries = self.query_generator.generate(query)

        ranked_lists = []

        # Perform retrieval for every query

        for search_query in queries:

            documents = self.hybrid_retriever.search(
                query=search_query,
                k=k,
                source=source
            )

            ranked_lists.append(documents)

        # Combine rankings and remove duplicates

        results = reciprocal_rank_fusion(
            ranked_lists=ranked_lists,
            top_k=k
        )

        return results