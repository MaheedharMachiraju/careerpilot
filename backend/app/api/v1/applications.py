from uuid import UUID

from fastapi import APIRouter, Depends, Query, Response, status
from psycopg import Connection

from app.core.security import CurrentUser, get_current_user
from app.db.session import get_db
from app.schemas.application import (
    ApplicationCreate,
    ApplicationRead,
    ApplicationStatus,
    ApplicationStatusUpdate,
    ApplicationUpdate,
)
from app.services import application_service

router = APIRouter(prefix="/api/v1/applications", tags=["applications"])


@router.get("")
def list_applications(
    status_filter: ApplicationStatus | None = Query(default=None, alias="status"),
    q: str | None = Query(default=None, max_length=120),
    limit: int = Query(default=20, ge=1, le=50),
    offset: int = Query(default=0, ge=0),
    user: CurrentUser = Depends(get_current_user),
    conn: Connection = Depends(get_db),
) -> dict:
    return application_service.list_applications(
        conn,
        user_id=user.id,
        status_filter=status_filter,
        q=q,
        limit=limit,
        offset=offset,
    )


@router.post("", response_model=ApplicationRead, status_code=status.HTTP_201_CREATED)
def create_application(
    payload: ApplicationCreate,
    user: CurrentUser = Depends(get_current_user),
    conn: Connection = Depends(get_db),
) -> dict:
    return application_service.create_application(conn, user.id, payload)


@router.patch("/{application_id}", response_model=ApplicationRead)
def update_application(
    application_id: UUID,
    payload: ApplicationUpdate,
    user: CurrentUser = Depends(get_current_user),
    conn: Connection = Depends(get_db),
) -> dict:
    return application_service.update_application(
        conn, user.id, application_id, payload
    )


@router.patch("/{application_id}/status", response_model=ApplicationRead)
def update_application_status(
    application_id: UUID,
    payload: ApplicationStatusUpdate,
    user: CurrentUser = Depends(get_current_user),
    conn: Connection = Depends(get_db),
) -> dict:
    return application_service.change_status(
        conn, user.id, application_id, payload.status
    )


@router.delete("/{application_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_application(
    application_id: UUID,
    user: CurrentUser = Depends(get_current_user),
    conn: Connection = Depends(get_db),
) -> Response:
    application_service.delete_application(conn, user.id, application_id)
    return Response(status_code=status.HTTP_204_NO_CONTENT)