from unittest.mock import MagicMock

from fastapi.testclient import TestClient

import app.main as main_module
from app.db.session import get_db


def test_health_check_runs_select_1(monkeypatch) -> None:
    mock_conn = MagicMock()
    monkeypatch.setattr(main_module.pool, "open", MagicMock())
    monkeypatch.setattr(main_module.pool, "close", MagicMock())

    def override_get_db():
        yield mock_conn

    main_module.app.dependency_overrides[get_db] = override_get_db
    try:
        with TestClient(main_module.app) as client:
            response = client.get("/api/v1/health")
    finally:
        main_module.app.dependency_overrides.clear()

    assert response.status_code == 200
    assert response.json() == {"status": "ok"}
    mock_conn.execute.assert_called_once_with("SELECT 1")