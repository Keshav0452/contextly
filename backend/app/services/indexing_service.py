import uuid
import logging

from sqlalchemy import select, update

from app.core.config import settings

from app.core.database import SessionLocal

from app.models.document import Document, DocumentStatus

from app.models.knowledge_base import KnowledgeBase

from app.rag.ingestion.document_loader import load_pdf

from app.rag.ingestion.text_splitter import split_documents

from app.rag.vector_store import get_vector_store

logger = logging.getLogger(__name__)


def process_document(document_id: uuid.UUID) -> None:

    with SessionLocal() as db:

        # Atomically claim a pending document

        result = db.execute(
            update(Document)
            .where(
                Document.id == document_id, Document.status == DocumentStatus.PENDING
            )
            .values(status=DocumentStatus.PROCESSING, error_message=None)
        )

        db.commit()

        if result.rowcount != 1:
            return

        vector_store = None

        chunk_ids = []

        try:

            statement = (
                select(Document, KnowledgeBase.user_id)
                .join(KnowledgeBase)
                .where(Document.id == document_id)
            )

            row = db.execute(statement).one()

            document, user_id = row

            knowledge_base_id = document.knowledge_base_id

            file_name = document.file_name

            root = settings.storage_dir.resolve()

            file_path = (root / document.file_path).resolve()

            if not file_path.is_relative_to(root):

                raise ValueError("Invalid storage path")

            # Release database transaction before heavy work

            db.commit()

            # 1. Load and preprocess PDF

            pages = load_pdf(
                file_path=file_path,
                document_id=document_id,
                knowledge_base_id=knowledge_base_id,
                user_id=user_id,
                file_name=file_name,
            )

            # 2. Split into chunks

            chunks = split_documents(pages)

            if not chunks:

                raise ValueError("No chunks generated")

            # 3. Initialize vector store

            vector_store = get_vector_store()

            chunk_ids = [chunk.metadata["chunk_id"] for chunk in chunks]

            # 4. Generate embeddings and index

            batch_size = 50

            for start in range(0, len(chunks), batch_size):

                vector_store.add_documents(
                    documents=chunks[start : start + batch_size],
                    ids=chunk_ids[start : start + batch_size],
                )

            # 5. Mark document as ready

            document = db.get(Document, document_id)

            document.status = DocumentStatus.READY

            document.chunk_count = len(chunks)

            document.error_message = None

            db.commit()

            logger.info("Document indexed: %s, chunks: %s", document_id, len(chunks))

        except Exception:

            db.rollback()

            logger.exception("Document indexing failed: %s", document_id)

            # Best-effort cleanup of partial indexing

            if vector_store is not None and chunk_ids:

                try:

                    vector_store.delete(ids=chunk_ids)

                except Exception:

                    logger.exception("Vector cleanup failed: %s", document_id)

            document = db.get(Document, document_id)

            if document is not None:

                document.status = DocumentStatus.FAILED

                document.chunk_count = 0

                document.error_message = "Document processing failed"

                db.commit()
