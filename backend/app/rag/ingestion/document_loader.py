import re
import uuid

from pathlib import Path

from pypdf import PdfReader

from langchain_core.documents import Document


def clean_text(text: str) -> str:

    text = text.replace("\r\n", "\n")
    text = text.replace("\r", "\n")
    text = text.replace("\x00", "")

    text = re.sub(r"[ \t]+", " ", text)

    text = re.sub(r"\n{3,}", "\n\n", text)

    return text.strip()


def load_pdf(
    file_path: Path,
    document_id: uuid.UUID,
    knowledge_base_id: uuid.UUID,
    user_id: uuid.UUID,
    file_name: str,
) -> list[Document]:

    reader = PdfReader(file_path)

    if reader.is_encrypted:

        raise ValueError("Encrypted PDFs are not supported")

    documents = []

    for page_number, page in enumerate(reader.pages, start=1):

        text = clean_text(page.extract_text() or "")

        if not text:
            continue

        page_id = str(
            uuid.uuid5(uuid.NAMESPACE_URL, f"{document_id}:page:{page_number}")
        )

        document = Document(
            page_content=text,
            metadata={
                "document_id": str(document_id),
                "knowledge_base_id": str(knowledge_base_id),
                "user_id": str(user_id),
                "source": file_name,
                "page": page_number,
                "page_id": page_id,
                "file_type": "pdf",
            },
        )

        documents.append(document)

    if not documents:

        raise ValueError("No extractable text found in PDF")

    return documents
