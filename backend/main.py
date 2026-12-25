import argparse

from config import TOP_K

from embedding_service import get_embedding_model

from vector_store import (
    get_vector_store,
    get_document_count
)

from ingestion_service import ingest_documents

from rag_service import (
    create_rag_chain,
    generate_answer
)


def run_ingestion(vector_store):

    result = ingest_documents(vector_store)

    print("\nIngestion completed.\n")

    for key, value in result.items():

        print(f"{key}: {value}")


def run_chat(vector_store):

    if get_document_count(vector_store) == 0:

        print("No documents found. Run ingestion first.")

        return

    rag_chain = create_rag_chain(
        vector_store=vector_store,
        k=TOP_K
    )

    print("\nContextly is ready!")

    print("Type 'exit' to quit.\n")

    while True:

        try:

            query = input("\nYou: ").strip()

            if query.lower() == "exit":

                print("Goodbye!")

                break

            if not query:

                print("Please enter a valid question.")

                continue

            result = generate_answer(
                query=query,
                rag_chain=rag_chain
            )

            print("\nContextly:", result["answer"])

            if result["sources"]:

                print("\nSources:")

                for source in result["sources"]:

                    print(
                        f"[{source['citation_id']}] "
                        f"{source['source']} "
                        f"- Page {source['page']}"
                    )

            if result["invalid_citations"]:

                print(
                    "\nWarning: Invalid citation IDs:",
                    result["invalid_citations"]
                )

        except (KeyboardInterrupt, EOFError):

            print("\nGoodbye!")

            break

        except Exception as error:

            print(f"\nSomething went wrong: {error}")


def main():

    parser = argparse.ArgumentParser(
        description="Contextly AI Knowledge Assistant"
    )

    parser.add_argument(
        "command",
        choices=["ingest", "chat", "stats"]
    )

    args = parser.parse_args()

    embeddings = get_embedding_model()

    vector_store = get_vector_store(embeddings)

    if args.command == "ingest":

        run_ingestion(vector_store)

    elif args.command == "chat":

        run_chat(vector_store)

    elif args.command == "stats":

        print(
            "Total stored chunks:",
            get_document_count(vector_store)
        )


if __name__ == "__main__":

    main()