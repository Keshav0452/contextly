from config import TOP_K

from embedding_service import get_embedding_model

from vector_store import (
    get_vector_store,
    get_all_documents
)

from retriever import search_documents_with_score

from bm25_retriever import BM25Retriever


def main():

    embeddings = get_embedding_model()

    vector_store = get_vector_store(
        embeddings
    )

    documents = get_all_documents(
        vector_store
    )

    if not documents:

        print("No indexed documents found.")

        return

    bm25_retriever = BM25Retriever(
        documents
    )

    print("Total indexed chunks:", len(documents))

    print("BM25 index is ready!")

    while True:

        query = input("\nEnter question: ").strip()

        if query.lower() == "exit":
            break

        if not query:
            continue

        semantic_results = search_documents_with_score(
            query=query,
            vector_store=vector_store,
            k=TOP_K
        )

        bm25_results = bm25_retriever.search_with_score(
            query=query,
            k=TOP_K
        )

        print("\n===== SEMANTIC SEARCH =====")

        for rank, (document, score) in enumerate(
            semantic_results,
            start=1
        ):

            print(f"\nRank: {rank}")

            print(f"Distance: {score:.4f}")

            print("Source:", document.metadata.get("source"))

            print("Page:", document.metadata.get("page"))

            print("Content:", document.page_content[:300])


        print("\n===== BM25 SEARCH =====")

        if not bm25_results:

            print("No matching documents found.")

        for rank, (document, score) in enumerate(
            bm25_results,
            start=1
        ):

            print(f"\nRank: {rank}")

            print(f"BM25 Score: {score:.4f}")

            print("Source:", document.metadata.get("source"))

            print("Page:", document.metadata.get("page"))

            print("Content:", document.page_content[:300])


if __name__ == "__main__":

    main()