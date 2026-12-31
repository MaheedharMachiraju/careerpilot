import pytest
from fastapi import HTTPException
from fastapi.security import HTTPAuthorizationCredentials

from app.core.security import get_current_user


def test_get_current_user_rejects_missing_token() -> None:
    with pytest.raises(HTTPException) as exc:
        get_current_user(credentials=None)
    assert exc.value.status_code == 401


def test_get_current_user_rejects_non_bearer_scheme() -> None:
    creds = HTTPAuthorizationCredentials(scheme="Basic", credentials="abc")
    with pytest.raises(HTTPException) as exc:
        get_current_user(credentials=creds)
    assert exc.value.status_code == 401