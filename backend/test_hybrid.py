from config import TOP_K
from config import CANDIDATE_K

from embedding_service import get_embedding_model

from vector_store import (
    get_vector_store,
    get_all_documents
)

from bm25_retriever import BM25Retriever
from hybrid_retriever import HybridRetriever


def main():

    embeddings = get_embedding_model()

    vector_store = get_vector_store(embeddings)

    documents = get_all_documents(vector_store)

    if not documents:
        print("No indexed documents found.")
        return

    bm25_retriever = BM25Retriever(documents)

    hybrid_retriever = HybridRetriever(
        vector_store=vector_store,
        bm25_retriever=bm25_retriever,
        candidate_k=CANDIDATE_K
    )

    print("Hybrid retriever is ready!")

    while True:

        query = input("\nEnter question: ").strip()

        if query.lower() == "exit":
            break

        if not query:
            continue

        results = hybrid_retriever.search(
            query=query,
            k=TOP_K
        )

        print("\nTotal retrieved chunks:", len(results))

        for index, document in enumerate(
            results,
            start=1
        ):

            print(f"\nDocument: {index}")

            print("Source:", document.metadata.get("source"))

            print("Page:", document.metadata.get("page"))

            print("Chunk ID:", document.metadata.get("chunk_id"))

            print("Content:", document.page_content)

            print("-" * 50)


if __name__ == "__main__":

    main()