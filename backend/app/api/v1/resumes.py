from uuid import UUID

from fastapi import APIRouter, Depends, File, Form, Response, UploadFile, status
from psycopg import Connection

from app.core.security import CurrentUser, get_current_user
from app.db.session import get_db
from app.schemas.resume import ResumeListItem, ResumeRead
from app.services import resume_service

router = APIRouter(prefix="/api/v1/resumes", tags=["resumes"])


@router.get("", response_model=list[ResumeListItem])
def list_resumes(
    user: CurrentUser = Depends(get_current_user),
    conn: Connection = Depends(get_db),
) -> list[dict]:
    return resume_service.list_resumes(conn, user.id)


@router.post("", response_model=ResumeRead, status_code=status.HTTP_201_CREATED)
async def upload_resume(
    title: str = Form(..., min_length=1, max_length=120),
    file: UploadFile = File(...),
    user: CurrentUser = Depends(get_current_user),
    conn: Connection = Depends(get_db),
) -> dict:
    return await resume_service.upload_resume(conn, user.id, title, file)


@router.delete("/{resume_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_resume(
    resume_id: UUID,
    user: CurrentUser = Depends(get_current_user),
    conn: Connection = Depends(get_db),
) -> Response:
    resume_service.delete_resume(conn, user.id, resume_id)
    return Response(status_code=status.HTTP_204_NO_CONTENT)