from collections.abc import Iterator

import pytest
from fastapi import status
from fastapi.testclient import TestClient

from robinson.api.api_main import create_app
from robinson.api.error_responses import ErrorResponses
from robinson.config.models.database_config import DatabaseConfig
from robinson.config.models.postgres_database_config import PostgresDatabaseConfig
from robinson.services.database.database import Database


class TestHealthDatabase:
    @pytest.fixture(name="client_with_unavailable_db")
    def fixture_client_unreachable_db(self) -> Iterator[TestClient]:
        """
        A real Database pointing to a port where nothing listens.
        """
        postgres = PostgresDatabaseConfig(host="127.0.0.1", port=1, username="user-name", password="secret-password")
        db = DatabaseConfig(provider="postgres", postgres=postgres)
        database = Database(db)

        app = create_app()
        app.state.database = database
        yield TestClient(app)
        database.dispose()

    def test_health_database_returns_ok(self, client_with_db: TestClient) -> None:
        response = client_with_db.get("/api/health/database")

        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        assert data["status"] == "ok"

    def test_health_database_returns_503_when_database_is_down(self, client_with_unavailable_db: TestClient) -> None:
        response = client_with_unavailable_db.get("/api/health/database")

        assert response.status_code == status.HTTP_503_SERVICE_UNAVAILABLE
        assert response.json() == {"detail": ErrorResponses.DATABASE_UNAVAILABLE.description}

    def test_health_database_returns_503_response_does_not_leak_connection_details(
            self, client_with_unavailable_db: TestClient
        ) -> None:
        response = client_with_unavailable_db.get("/api/health/database")

        assert response.status_code == status.HTTP_503_SERVICE_UNAVAILABLE
        for detail in ["127.0.0.1", "user-name", "secret-password", "postgres"]:
            assert detail not in response.text
