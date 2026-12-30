import uuid

from pathlib import Path

from fastapi import UploadFile, HTTPException

from app.core.config import settings

CHUNK_SIZE = 1024 * 1024


def validate_pdf(file: UploadFile) -> None:

    filename = file.filename or ""

    if Path(filename).suffix.lower() != ".pdf":

        raise HTTPException(status_code=415, detail="Only PDF files are supported")

    max_size = settings.max_upload_size_mb * 1024 * 1024

    if file.size is not None and file.size > max_size:

        raise HTTPException(status_code=413, detail="File exceeds maximum allowed size")

    file.file.seek(0)

    signature = file.file.read(5)

    file.file.seek(0)

    if signature != b"%PDF-":

        raise HTTPException(status_code=415, detail="Invalid PDF file")


def save_pdf(
    file: UploadFile,
    user_id: uuid.UUID,
    knowledge_base_id: uuid.UUID,
    document_id: uuid.UUID,
) -> tuple[str, int]:

    validate_pdf(file)

    relative_path = Path(str(user_id)) / str(knowledge_base_id) / f"{document_id}.pdf"

    destination = settings.storage_dir / relative_path

    destination.parent.mkdir(parents=True, exist_ok=True)

    max_size = settings.max_upload_size_mb * 1024 * 1024

    total_size = 0

    try:

        with destination.open("xb") as output:

            while True:

                chunk = file.file.read(CHUNK_SIZE)

                if not chunk:
                    break

                total_size += len(chunk)

                if total_size > max_size:

                    raise HTTPException(
                        status_code=413, detail="File exceeds maximum allowed size"
                    )

                output.write(chunk)

    except FileExistsError:

        raise HTTPException(status_code=409, detail="Document file already exists")

    except Exception:

        destination.unlink(missing_ok=True)

        raise

    return relative_path.as_posix(), total_size


def delete_stored_file(relative_path: str) -> None:

    root = settings.storage_dir.resolve()

    path = (root / relative_path).resolve()

    if not path.is_relative_to(root):

        raise ValueError("Invalid storage path")

    path.unlink(missing_ok=True)
