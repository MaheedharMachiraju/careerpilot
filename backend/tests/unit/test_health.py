from unittest.mock import MagicMock
from fastapi.testclient import TestClient

import app.main as main_module


def test_health_check_runs_select_1(monkeypatch) -> None:
    mock_session = MagicMock()
    mock_context = MagicMock()
    mock_context.__enter__.return_value = mock_session
    mock_context.__exit__.return_value = None

    monkeypatch.setattr(main_module, "SessionLocal", lambda: mock_context)

    client = TestClient(main_module.app)
    response = client.get("/api/v1/health")

    assert response.status_code == 200
    assert response.json() == {"status": "ok"}
    mock_session.execute.assert_called_once()
    executed_sql = mock_session.execute.call_args[0][0]
    assert str(executed_sql) == "SELECT 1"