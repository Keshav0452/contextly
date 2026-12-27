from langchain_core.documents import Document

from parent_store import ParentDocumentStore


class ParentDocumentRetriever:

    def __init__(self, parent_store: ParentDocumentStore):

        self.parent_store = parent_store

    def expand(
        self,
        children: list[Document]
    ) -> list[Document]:

        parents = []

        seen_ids = set()

        for child in children:

            parent_id = child.metadata["page_id"]

            if parent_id in seen_ids:
                continue

            parent = self.parent_store.get(parent_id)

            if parent is not None:

                parents.append(parent)

                seen_ids.add(parent_id)

        return parents