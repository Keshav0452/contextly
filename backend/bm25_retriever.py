import re

from rank_bm25 import BM25Okapi

from langchain_core.documents import Document


def tokenize(text: str) -> list[str]:

    return re.findall(
        r"\w+(?:-\w+)*",
        text.lower()
    )


class BM25Retriever:

    def __init__(
        self,
        documents: list[Document]
    ):

        if not documents:
            raise ValueError(
                "Cannot create BM25 index without documents."
            )

        self.documents = documents

        self.tokenized_documents = [
            tokenize(document.page_content)
            for document in documents
        ]

        self.bm25 = BM25Okapi(
            self.tokenized_documents
        )


    def search_with_score(
        self,
        query: str,
        k: int = 4,
        source: str | None = None
    ) -> list[tuple[Document, float]]:

        tokenized_query = tokenize(query)

        if not tokenized_query or k <= 0:
            return []

        scores = self.bm25.get_scores(
            tokenized_query
        )

        ranked_indices = sorted(
            range(len(scores)),
            key=lambda index: scores[index],
            reverse=True
        )

        results = []

        query_terms = set(tokenized_query)

        for index in ranked_indices:

            if (
                source is not None
                and self.documents[index].metadata.get("source") != source
            ):
                continue

            document_terms = set(
                self.tokenized_documents[index]
            )

            if not query_terms.intersection(document_terms):
                continue

            results.append(
                (
                    self.documents[index],
                    float(scores[index])
                )
            )

            if len(results) == k:
                break

        return results


    def search(
        self,
        query: str,
        k: int = 4,
        source: str | None = None
    ) -> list[Document]:

        results = self.search_with_score(
            query=query,
            k=k,
            source=source
        )

        return [
            document
            for document, score in results
        ]