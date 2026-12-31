from datetime import date, datetime
from typing import Literal
from uuid import UUID

from pydantic import BaseModel, Field

ApplicationStatus = Literal[
    "wishlist",
    "applied",
    "assessment",
    "interview",
    "offer",
    "rejected",
    "withdrawn",
]


class ApplicationCreate(BaseModel):
    company: str = Field(min_length=1, max_length=120)
    role: str = Field(min_length=1, max_length=120)
    job_url: str | None = Field(default=None, max_length=500)
    location: str | None = Field(default=None, max_length=120)
    status: ApplicationStatus = "applied"
    applied_on: date | None = None
    follow_up_on: date | None = None
    resume_id: UUID | None = None
    job_description: str | None = Field(default=None, max_length=15000)
    notes: str | None = Field(default=None, max_length=5000)


class ApplicationUpdate(BaseModel):
    company: str | None = Field(default=None, min_length=1, max_length=120)
    role: str | None = Field(default=None, min_length=1, max_length=120)
    job_url: str | None = Field(default=None, max_length=500)
    location: str | None = Field(default=None, max_length=120)
    applied_on: date | None = None
    follow_up_on: date | None = None
    resume_id: UUID | None = None
    job_description: str | None = Field(default=None, max_length=15000)
    notes: str | None = Field(default=None, max_length=5000)


class ApplicationStatusUpdate(BaseModel):
    status: ApplicationStatus


class ApplicationRead(BaseModel):
    id: UUID
    user_id: UUID
    company: str
    role: str
    job_url: str | None = None
    location: str | None = None
    status: ApplicationStatus
    applied_on: date | None = None
    follow_up_on: date | None = None
    resume_id: UUID | None = None
    job_description: str | None = None
    notes: str | None = None
    created_at: datetime
    updated_at: datetime