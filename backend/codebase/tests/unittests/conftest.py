from collections.abc import Iterator
from types import SimpleNamespace

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import Engine, create_engine
from sqlalchemy.orm import Session, sessionmaker
from sqlalchemy.pool import StaticPool

from robinson.api.api_main import app, create_app


@pytest.fixture(scope="session")
def client() -> TestClient:
    return TestClient(app)


@pytest.fixture(scope="session")
def client_with_db() -> Iterator[TestClient]:
    """
    Fixture that provides a TestClient with SQLite database session.
    """
    # poolclass: Only one connection is used.
    # connect_args: {"check_same_thread": False} is used to allow the connection to be shared across threads.
    engine: Engine = create_engine("sqlite:///:memory:", poolclass=StaticPool, connect_args={"check_same_thread": False})
    session_factory: sessionmaker[Session] = sessionmaker(bind=engine, autoflush=False, expire_on_commit=True)

    app_with_db = create_app()
    app_with_db.state.database = SimpleNamespace(session_factory=session_factory)
    yield TestClient(app_with_db)
    engine.dispose()
