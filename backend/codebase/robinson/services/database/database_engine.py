import logging
from sqlalchemy import Engine, create_engine
from sqlalchemy.engine import URL

from robinson.services.database.providers import Providers
from robinson.config.loader import get_config
from robinson.config.models.database_config import DatabaseConfig
from robinson.config.models.postgres_database_config import PostgresDatabaseConfig


class DatabaseEngine:
    def __init__(self):
        pass

    def create_db_engine(self) -> Engine:
        """
        Creates a SQLAlchemy Engine based on the database configuration.

        Returns:
            Engine: The SQLAlchemy Engine instance.
        """
        database_url = self._resolve_database_provider_and_url()
        engine = create_engine(database_url, pool_pre_ping=True)
        logging.info("Database engine created successfully.")
        return engine

    def _build_database_url(self, database_config: PostgresDatabaseConfig) -> URL:
        """
        Builds the URL object from the PostgresDatabaseConfig configuration.

        Args:
            database_config: The PostgreSQL database configuration.

        Returns:
            URL: postgresql://user:password@host:port/database
        """
        postgres_url = URL.create(
            "postgresql+psycopg",
            username=database_config.username,
            password=database_config.password,
            host=database_config.host,
            port=database_config.port,
            database=database_config.database
        )
        logging.info("Database URL: %s", postgres_url)
        return postgres_url

    def _resolve_database_provider_and_url(self) -> URL:
        """
        Resolve the database provider and connection URL from the configuration.

        Args:
            None

        Returns:
            URL: The SQLAlchemy database connection URL.

        Raises:
            RuntimeError: If the configured database provider is not supported.
        """
        database_config: DatabaseConfig = get_config().boot.db

        if database_config.provider == Providers.POSTGRES:
            database_url = self._build_database_url(database_config.postgres)
        else:
            raise RuntimeError(
                f"Unsupported or empty database provider: '{database_config.provider}'."
                f"Possible values: {[vendor for vendor in Providers]}"
            )

        return database_url
