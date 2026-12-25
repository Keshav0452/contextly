from langchain_google_genai import GoogleGenerativeAIEmbeddings
from langchain_core.documents import Document
from config import EMBEDDING_MODEL


def get_embedding_model() -> GoogleGenerativeAIEmbeddings:

    embeddings = GoogleGenerativeAIEmbeddings(
        model=EMBEDDING_MODEL
    )

    return embeddings


def embed_chunks(
    chunks: list[Document],
    embeddings: GoogleGenerativeAIEmbeddings
) -> list[list[float]]:

    texts = [chunk.page_content for chunk in chunks]

    if not texts:
        return []

    vectors = embeddings.embed_documents(texts)

    return vectors


def embed_query(
    query: str,
    embeddings: GoogleGenerativeAIEmbeddings
) -> list[float]:

    vector = embeddings.embed_query(query)

    return vector