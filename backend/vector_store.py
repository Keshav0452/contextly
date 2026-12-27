from pathlib import Path

from langchain_chroma import Chroma
from langchain_core.documents import Document
from langchain_google_genai import GoogleGenerativeAIEmbeddings
from config import CHROMA_DIR, COLLECTION_NAME  


CHROMA_DIR = Path(__file__).resolve().parent / "chroma_db"

COLLECTION_NAME = "contextly_documents"


def get_vector_store(
    embeddings: GoogleGenerativeAIEmbeddings
) -> Chroma:

    vector_store = Chroma(
        collection_name=COLLECTION_NAME,
        embedding_function=embeddings,
        persist_directory=str(CHROMA_DIR)
    )

    return vector_store


def index_documents(
    chunks: list[Document],
    vector_store: Chroma
) -> int:

    if not chunks:
        return 0

    existing_data = vector_store.get(
        include=[]
    )

    existing_ids = set(existing_data["ids"])

    new_chunks = [
        chunk for chunk in chunks
        if chunk.metadata["chunk_id"] not in existing_ids
    ]

    if not new_chunks:
        print("All chunks are already indexed.")
        return 0

    new_ids = [
        chunk.metadata["chunk_id"]
        for chunk in new_chunks
    ]

    vector_store.add_documents(
        documents=new_chunks,
        ids=new_ids
    )

    return len(new_chunks)


def get_document_count(
    vector_store: Chroma
) -> int:

    data = vector_store.get(include=[])

    return len(data["ids"])


def get_all_documents(
    vector_store: Chroma
) -> list[Document]:

    data = vector_store.get(
        include=["documents", "metadatas"]
    )

    documents = []

    for chunk_id, text, metadata in zip(
        data["ids"],
        data["documents"],
        data["metadatas"]
    ):

        document = Document(
            id=chunk_id,
            page_content=text,
            metadata=metadata or {}
        )

        documents.append(document)

    return documents