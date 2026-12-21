import pytest

from robinson.config.models.database_config import DatabaseConfig
from robinson.config.models.postgres_database_config import PostgresDatabaseConfig
from robinson.services.database.database import Database
from robinson.services.database.providers import Providers


class TestDatabase:
    @pytest.fixture(name="postgres_database_config")
    def fixture_postgres_database_config(self) -> DatabaseConfig:
        postgres_database_config = PostgresDatabaseConfig(
            host="localhost",
            port=5432,
            database="robinson",
            username="robinson",
            password="Password123"
        )
        return DatabaseConfig(provider="postgres", postgres=postgres_database_config)

    def test_database_url_was_correctly_built(self, postgres_database_config: DatabaseConfig) -> None:
        database = Database(postgres_database_config)
        expected_url = "postgresql+psycopg://robinson:Password123@localhost:5432/robinson"
        assert database.engine.url.render_as_string(hide_password=False) == expected_url

    def test_in_database_url_password_is_hidden(self, postgres_database_config: DatabaseConfig) -> None:
        database = Database(postgres_database_config)
        expected_url = "postgresql+psycopg://robinson:***@localhost:5432/robinson"
        assert str(database.engine.url) == expected_url

    @pytest.mark.parametrize("provider", ["postgres", "POSTGRES", "Postgres"])
    def test_provider_is_not_case_sensitive(self, provider: str) -> None:
        database_config = DatabaseConfig(provider=provider)
        database = Database(database_config)
        assert database.engine.dialect.name == "postgresql"

    @pytest.mark.parametrize("provider", ["", "mysql", "sqlite", " postgres"])
    def test_empty_or_unsupported_provider_raises(self, provider: str) -> None:
        database_config = DatabaseConfig(provider=provider)

        with pytest.raises(RuntimeError, match="Unsupported or empty database provider"):
            Database(database_config)

    def test_error_message_lists_the_possible_values(self) -> None:
        with pytest.raises(RuntimeError) as error:
            Database(DatabaseConfig(provider="mysql"))

        for provider in Providers:
            assert provider.value in str(error.value)
