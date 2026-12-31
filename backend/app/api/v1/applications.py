from fastapi import APIRouter, Depends, Query
from psycopg import Connection

from app.core.security import CurrentUser, get_current_user
from app.db.session import get_db
from app.repositories import application_repo

router = APIRouter(prefix="/api/v1/applications", tags=["applications"])


@router.get("")
def list_applications(
    limit: int = Query(default=20, ge=1, le=50),
    offset: int = Query(default=0, ge=0),
    user: CurrentUser = Depends(get_current_user),
    conn: Connection = Depends(get_db),
) -> dict:
    items, total = application_repo.list_by_user(
        conn, user_id=user.id, limit=limit, offset=offset
    )
    return {"items": items, "total": total, "limit": limit, "offset": offset}