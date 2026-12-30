import re
import uuid

from langchain_core.documents import Document

from app.schemas.chat import CitationResponse


def extract_citation_numbers(answer: str) -> list[int]:

    matches = re.findall(r"\[(\d+)\]", answer)

    numbers = [int(number) for number in matches]

    return list(dict.fromkeys(numbers))


def build_citations(answer: str, documents: list[Document]) -> list[CitationResponse]:

    citation_numbers = extract_citation_numbers(answer)

    citations = []

    for number in citation_numbers:

        if not 1 <= number <= len(documents):

            continue

        document = documents[number - 1]

        citation = CitationResponse(
            citation_number=number,
            document_id=uuid.UUID(document.metadata["document_id"]),
            source_name=document.metadata["source"],
            page=document.metadata["page"],
            source_snapshot=document.page_content,
        )

        citations.append(citation)

    return citations
