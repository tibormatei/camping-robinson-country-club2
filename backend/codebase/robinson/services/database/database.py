import logging

from sqlalchemy import Engine, create_engine
from sqlalchemy.engine import URL
from sqlalchemy.orm import Session, sessionmaker

from robinson.config.models.database_config import DatabaseConfig
from robinson.config.models.postgres_database_config import PostgresDatabaseConfig
from robinson.services.database.providers import Providers


class Database:
    """
    The connection to the database: the engine and the session factory.
    """

    def __init__(self, database_config: DatabaseConfig) -> None:
        self.logger = logging.getLogger(__name__)
        self.engine: Engine = self.create_db_engine(database_config)
        self.session_local: sessionmaker[Session] = sessionmaker(bind=self.engine, autoflush=False, expire_on_commit=True)

    def dispose(self) -> None:
        """
        Closes all connections of the pool.
        """
        self.engine.dispose()

    def create_db_engine(self, database_config: DatabaseConfig) -> Engine:
        """
        Creates a SQLAlchemy Engine based on the database configuration.

        Returns:
            Engine: The SQLAlchemy Engine instance.
        """
        database_url = self._resolve_database_provider_and_url(database_config)
        self.logger.info("Database URL: %s", database_url)

        engine = create_engine(database_url, pool_pre_ping=True)
        self.logger.info("Database engine created successfully.")

        return engine

    def _resolve_database_provider_and_url(self, database_config: DatabaseConfig) -> URL:
            """
            Resolves the connection URL from the configured database provider.
    
            Args:
                database_config: The database configuration object.
    
            Returns:
                URL: The SQLAlchemy database connection URL.
    
            Raises:
                RuntimeError: If the configured database provider is not supported.
            """
            if database_config.provider.lower() == Providers.POSTGRES:
                return self._build_postgres_url(database_config.postgres)
    
            raise RuntimeError(
                f"Unsupported or empty database provider: {repr(database_config.provider)}. "
                f"Possible values: {[vendor for vendor in Providers]}"
            )

    def _build_postgres_url(self, postgres_database_config: PostgresDatabaseConfig) -> URL:
        """
        Builds the connection URL of a PostgreSQL database.

        Args:
            postgres_database_config: The PostgreSQL database configuration object.

        Returns:
            URL: postgresql+psycopg://user:password@host:port/database
        """
        postgres_url = URL.create(
            "postgresql+psycopg",
            username=postgres_database_config.username,
            password=postgres_database_config.password,
            host=postgres_database_config.host,
            port=postgres_database_config.port,
            database=postgres_database_config.database
        )
        return postgres_url
