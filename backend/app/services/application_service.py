from typing import Any
from uuid import UUID

from fastapi import HTTPException, status
from psycopg import Connection

from app.repositories import application_repo
from app.schemas.application import ApplicationCreate, ApplicationUpdate

CLOSED_STATUSES = {"rejected", "withdrawn"}


def list_applications(
    conn: Connection,
    user_id: UUID,
    status_filter: str | None = None,
    q: str | None = None,
    limit: int = 20,
    offset: int = 0,
) -> dict[str, Any]:
    items, total = application_repo.list_by_user(
        conn, user_id=user_id, status=status_filter, q=q, limit=limit, offset=offset
    )
    return {"items": items, "total": total, "limit": limit, "offset": offset}


def create_application(
    conn: Connection, user_id: UUID, payload: ApplicationCreate
) -> dict[str, Any]:
    data = payload.model_dump()
    if data["status"] in CLOSED_STATUSES:
        data["follow_up_on"] = None
    return application_repo.create(conn, user_id, data)


def update_application(
    conn: Connection,
    user_id: UUID,
    application_id: UUID,
    payload: ApplicationUpdate,
) -> dict[str, Any]:
    fields = payload.model_dump(exclude_unset=True)
    updated = application_repo.update(conn, user_id, application_id, fields)
    if updated is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Application not found",
        )
    return updated


def change_status(
    conn: Connection, user_id: UUID, application_id: UUID, new_status: str
) -> dict[str, Any]:
    clear_follow_up = new_status in CLOSED_STATUSES
    updated = application_repo.update_status(
        conn, user_id, application_id, new_status, clear_follow_up=clear_follow_up
    )
    if updated is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Application not found",
        )
    return updated


def delete_application(
    conn: Connection, user_id: UUID, application_id: UUID
) -> None:
    deleted = application_repo.delete(conn, user_id, application_id)
    if not deleted:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Application not found",
        )