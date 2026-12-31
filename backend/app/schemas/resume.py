from datetime import datetime
from uuid import UUID

from pydantic import BaseModel


class ResumeRead(BaseModel):
    id: UUID
    user_id: UUID
    title: str
    extracted_text: str | None = None
    created_at: datetime


class ResumeListItem(BaseModel):
    id: UUID
    user_id: UUID
    title: str
    created_at: datetime