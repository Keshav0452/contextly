from sentence_transformers import CrossEncoder
from langchain_core.documents import Document


class DocumentReranker:

    def __init__(self, model_name: str):

        self.model = CrossEncoder(model_name)


    def rerank(
        self,
        query: str,
        documents: list[Document],
        k: int = 4
    ) -> list[Document]:

        if not documents or k <= 0:
            return []

        # Create query-document pairs

        pairs = [
            (query, document.page_content)
            for document in documents
        ]

        # Generate relevance scores

        scores = self.model.predict(pairs)

        # Associate documents with scores

        scored_documents = list(
            zip(documents, scores)
        )

        # Sort by relevance

        scored_documents.sort(
            key=lambda item: item[1],
            reverse=True
        )

        # Return top K documents

        return [
            document
            for document, score
            in scored_documents[:k]
        ]