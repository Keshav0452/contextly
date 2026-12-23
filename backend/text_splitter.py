
import uuid

from langchain_core.documents import Document
from langchain_text_splitters import (
    RecursiveCharacterTextSplitter
)


def split_documents(
    documents: list[Document],
    chunk_size: int = 1000,
    chunk_overlap: int = 200
) -> list[Document]:

    splitter = RecursiveCharacterTextSplitter(
        chunk_size=chunk_size,
        chunk_overlap=chunk_overlap,
        length_function=len,
        add_start_index=True
    )

    chunks = splitter.split_documents(documents)

    page_chunk_counts = {}

    for chunk in chunks:

        page_id = chunk.metadata["page_id"]

        chunk_index = page_chunk_counts.get(page_id, 0)

        chunk_id = str(
            uuid.uuid5(
                uuid.NAMESPACE_URL,
                f"{page_id}:chunk:{chunk_index}"
            )
        )

        chunk.metadata.update({
            "chunk_id": chunk_id,
            "chunk_index": chunk_index,
            "chunk_character_count": len(
                chunk.page_content
            )
        })

        chunk.id = chunk_id

        page_chunk_counts[page_id] = chunk_index + 1

    return chunks
