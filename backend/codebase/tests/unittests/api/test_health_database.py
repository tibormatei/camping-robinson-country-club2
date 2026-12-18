from fastapi import status
from fastapi.testclient import TestClient


class TestHealthDatabase:
    def test_health_database_returns_ok(self, client_with_db: TestClient) -> None:
        response = client_with_db.get("/api/health/database")

        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        assert data["status"] == "ok"
