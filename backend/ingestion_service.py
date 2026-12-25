from langchain_chroma import Chroma

from config import (
    DATA_DIR,
    CHUNK_SIZE,
    CHUNK_OVERLAP
)

from document_loader import load_documents

from document_processor import preprocess_documents

from text_splitter import split_documents

from vector_store import (
    index_documents,
    get_document_count
)


def ingest_documents(
    vector_store: Chroma
) -> dict:

    # Step 1: Load documents

    documents = load_documents(str(DATA_DIR))


    # Step 2: Preprocess documents

    processed_documents = preprocess_documents(
        documents
    )


    # Step 3: Split documents

    chunks = split_documents(
        documents=processed_documents,
        chunk_size=CHUNK_SIZE,
        chunk_overlap=CHUNK_OVERLAP
    )


    # Step 4: Index documents

    indexed_count = index_documents(
        chunks,
        vector_store
    )


    # Step 5: Return ingestion statistics

    return {
        "raw_documents": len(documents),
        "processed_documents": len(processed_documents),
        "total_chunks": len(chunks),
        "newly_indexed_chunks": indexed_count,
        "total_stored_chunks": get_document_count(
            vector_store
        )
    }