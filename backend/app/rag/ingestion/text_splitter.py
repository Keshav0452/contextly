import uuid

from langchain_core.documents import Document

from langchain_text_splitters import RecursiveCharacterTextSplitter

from app.core.config import settings


def split_documents(documents: list[Document]) -> list[Document]:

    splitter = RecursiveCharacterTextSplitter(
        chunk_size=settings.chunk_size,
        chunk_overlap=settings.chunk_overlap,
        length_function=len,
        add_start_index=True,
    )

    chunks = splitter.split_documents(documents)

    page_counters = {}

    for chunk in chunks:

        page_id = chunk.metadata["page_id"]

        chunk_index = page_counters.get(page_id, 0)

        chunk_id = str(uuid.uuid5(uuid.NAMESPACE_URL, f"{page_id}:chunk:{chunk_index}"))

        chunk.id = chunk_id

        chunk.metadata["chunk_id"] = chunk_id

        chunk.metadata["chunk_index"] = chunk_index

        page_counters[page_id] = chunk_index + 1

    return chunks
