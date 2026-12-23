
import re
import uuid
from pathlib import Path

from langchain_core.documents import Document


def clean_text(text: str) -> str:

    # Normalize line endings
    text = text.replace("\r\n", "\n")
    text = text.replace("\r", "\n")

    # Remove null characters
    text = text.replace("\x00", "")

    # Remove unnecessary spaces and tabs
    text = re.sub(r"[ \t]+", " ", text)

    # Remove spaces around line breaks
    text = re.sub(r" *\n *", "\n", text)

    # Remove excessive blank lines
    text = re.sub(r"\n{3,}", "\n\n", text)

    return text.strip()


def enrich_metadata(document: Document) -> dict:

    metadata = document.metadata.copy()

    source = metadata["source"]
    page = metadata["page"]

    document_id = str(
        uuid.uuid5(uuid.NAMESPACE_URL, source)
    )

    page_id = str(
        uuid.uuid5(
            uuid.NAMESPACE_URL,
            f"{document_id}:page:{page}"
        )
    )

    title = Path(source).stem.replace("_", " ").title()

    metadata.update({
        "document_id": document_id,
        "page_id": page_id,
        "title": title,
        "character_count": len(document.page_content)
    })

    return metadata


def preprocess_documents(
    documents: list[Document]
) -> list[Document]:

    processed_documents = []

    for document in documents:

        cleaned_text = clean_text(document.page_content)

        if not cleaned_text:
            continue

        processed_document = Document(
            page_content=cleaned_text,
            metadata=document.metadata.copy()
        )

        processed_document.metadata = enrich_metadata(
            processed_document
        )

        processed_documents.append(processed_document)

    return processed_documents
