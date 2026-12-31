from fastapi import APIRouter, Depends
from psycopg import Connection

from app.core.security import CurrentUser, get_current_user
from app.db.session import get_db
from app.repositories import dashboard_repo

router = APIRouter(prefix="/api/v1/dashboard", tags=["dashboard"])


@router.get("/stats")
def get_dashboard_stats(
    user: CurrentUser = Depends(get_current_user),
    conn: Connection = Depends(get_db),
) -> dict:
    return dashboard_repo.get_stats(conn, user.id)


@router.get("/follow-ups")
def get_due_follow_ups(
    user: CurrentUser = Depends(get_current_user),
    conn: Connection = Depends(get_db),
) -> list[dict]:
    return dashboard_repo.get_due_follow_ups(conn, user.id)