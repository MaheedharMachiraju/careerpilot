import io
from typing import Any
from uuid import UUID

from fastapi import HTTPException, UploadFile, status
from psycopg import Connection
from pypdf import PdfReader

from app.repositories import resume_repo

MAX_FILE_SIZE_BYTES = 5 * 1024 * 1024  # 5 MB
PDF_MAGIC_BYTES = b"%PDF-"


def list_resumes(conn: Connection, user_id: UUID) -> list[dict[str, Any]]:
    return resume_repo.list_by_user(conn, user_id)


async def upload_resume(
    conn: Connection,
    user_id: UUID,
    title: str,
    file: UploadFile,
) -> dict[str, Any]:
    clean_title = title.strip()
    if not clean_title or len(clean_title) > 120:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Title must be between 1 and 120 characters",
        )

    content = await file.read(MAX_FILE_SIZE_BYTES + 1)
    if len(content) > MAX_FILE_SIZE_BYTES:
        raise HTTPException(
            status_code=status.HTTP_413_REQUEST_ENTITY_TOO_LARGE,
            detail="PDF must be 5 MB or smaller",
        )

    if not content.startswith(PDF_MAGIC_BYTES):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid file type. Only real PDF files are allowed",
        )

    try:
        reader = PdfReader(io.BytesIO(content))
        pages = [page.extract_text() or "" for page in reader.pages]
        extracted_text = "\n".join(pages).strip() or None
    except Exception as exc:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Could not read PDF file",
        ) from exc

    return resume_repo.create(conn, user_id, clean_title, extracted_text)


def delete_resume(conn: Connection, user_id: UUID, resume_id: UUID) -> None:
    deleted = resume_repo.delete(conn, user_id, resume_id)
    if not deleted:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Resume not found",
        )