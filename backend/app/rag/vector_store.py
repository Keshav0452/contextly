from functools import lru_cache
import uuid

from langchain_google_genai import GoogleGenerativeAIEmbeddings

from langchain_chroma import Chroma

from app.core.config import settings


@lru_cache(maxsize=1)
def get_embedding_model():

    return GoogleGenerativeAIEmbeddings(model=settings.embedding_model)


@lru_cache(maxsize=1)
def get_vector_store() -> Chroma:

    return Chroma(
        collection_name=settings.chroma_collection,
        embedding_function=get_embedding_model(),
        persist_directory=str(settings.chroma_dir),
    )


def delete_document_vectors(document_id: uuid.UUID) -> None:

    vector_store = get_vector_store()

    vector_store.delete(where={"document_id": str(document_id)})


@lru_cache(maxsize=1)
def get_demo_vector_store() -> Chroma:

    return Chroma(
        collection_name=settings.demo_collection,

        embedding_function=get_embedding_model(),

        persist_directory=str(settings.chroma_dir)
    )