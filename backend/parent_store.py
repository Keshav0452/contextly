from langchain_core.documents import Document

class ParentDocumentStore:

    def __init__(self, documents: list[Document]):

        self.documents = {
            document.metadata["page_id"]: document
            for document in documents
        }

    def get(self, parent_id: str) -> Document | None:

        return self.documents.get(parent_id)