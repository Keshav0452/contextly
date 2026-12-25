import re

from langchain_core.documents import Document


def extract_citation_ids(answer: str) -> list[int]:

    matches = re.findall(r"\[(\d+)\]", answer)

    citation_ids = list(
        dict.fromkeys(int(match) for match in matches)
    )

    return citation_ids


def build_sources(
    answer: str,
    documents: list[Document]
) -> list[dict]:

    citation_ids = extract_citation_ids(answer)

    sources = []

    for citation_id in citation_ids:

        if not 1 <= citation_id <= len(documents):
            continue

        document = documents[citation_id - 1]

        source = {
            "citation_id": citation_id,
            "document_id": document.metadata.get("document_id"),
            "chunk_id": document.metadata.get("chunk_id"),
            "source": document.metadata.get("source"),
            "title": document.metadata.get("title"),
            "page": document.metadata.get("page"),
            "content": document.page_content
        }

        sources.append(source)

    return sources