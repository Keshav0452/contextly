
from pathlib import Path

from pypdf import PdfReader
from langchain_core.documents import Document


def load_pdf(file_path: Path) -> list[Document]:

    documents = []

    reader = PdfReader(file_path)

    for page_number, page in enumerate(
        reader.pages, start=1
    ):

        text = page.extract_text()

        if not text or not text.strip():
            continue

        document = Document(
            page_content=text.strip(),
            metadata={
                "source": file_path.name,
                "file_type": "pdf",
                "page": page_number
            }
        )

        documents.append(document)

    return documents


def load_documents(directory_path: str) -> list[Document]:

    directory = Path(directory_path)

    if not directory.is_dir():
        raise ValueError(
            f"Invalid directory: {directory_path}"
        )

    all_documents = []

    pdf_files = sorted(directory.glob("*.pdf"))

    for file_path in pdf_files:

        try:

            documents = load_pdf(file_path)

            all_documents.extend(documents)

            print(
                f"Loaded: {file_path.name} "
                f"| Pages: {len(documents)}"
            )

        except Exception as error:

            print(
                f"Failed to load {file_path.name}: {error}"
            )

    return all_documents
