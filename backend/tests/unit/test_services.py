import asyncio
import io
from unittest.mock import MagicMock
from uuid import uuid4

import pytest
from fastapi import HTTPException, UploadFile

from app.schemas.application import ApplicationCreate, ApplicationUpdate
from app.services import application_service, resume_service


def test_cross_user_update_returns_404() -> None:
    mock_conn = MagicMock()
    mock_conn.execute.return_value.fetchone.return_value = None
    user_b = uuid4()
    user_a_app_id = uuid4()

    with pytest.raises(HTTPException) as exc:
        application_service.update_application(
            mock_conn, user_b, user_a_app_id, ApplicationUpdate(notes="hijack")
        )

    assert exc.value.status_code == 404
    sql, params = mock_conn.execute.call_args[0]
    assert "user_id = %s" in sql
    assert user_b in params


def test_cross_user_delete_application_returns_404() -> None:
    mock_conn = MagicMock()
    mock_conn.execute.return_value.rowcount = 0
    user_b = uuid4()
    user_a_app_id = uuid4()

    with pytest.raises(HTTPException) as exc:
        application_service.delete_application(mock_conn, user_b, user_a_app_id)

    assert exc.value.status_code == 404


def test_rejected_status_clears_follow_up_date() -> None:
    mock_conn = MagicMock()
    mock_conn.execute.return_value.fetchone.return_value = {
        "id": uuid4(),
        "status": "rejected",
        "follow_up_on": None,
    }
    payload = ApplicationCreate(
        company="Acme",
        role="SDE Intern",
        status="rejected",
        follow_up_on="2027-02-01",
    )

    application_service.create_application(mock_conn, uuid4(), payload)
    _, params = mock_conn.execute.call_args[0]
    assert params[7] is None  # follow_up_on index in INSERT


def test_upload_rejects_fake_pdf_magic_bytes() -> None:
    mock_conn = MagicMock()
    fake_file = UploadFile(
        filename="resume.pdf",
        file=io.BytesIO(b"not a real pdf file"),
    )

    with pytest.raises(HTTPException) as exc:
        asyncio.run(resume_service.upload_resume(mock_conn, uuid4(), "My CV", fake_file))

    assert exc.value.status_code == 400
    assert "PDF" in exc.value.detail


def test_cross_user_delete_resume_returns_404() -> None:
    mock_conn = MagicMock()
    mock_conn.execute.return_value.rowcount = 0

    with pytest.raises(HTTPException) as exc:
        resume_service.delete_resume(mock_conn, uuid4(), uuid4())

    assert exc.value.status_code == 404