from collections.abc import Iterator

from fastapi import Request
from sqlalchemy.orm import Session


def get_db_session(request: Request) -> Iterator[Session]:
    """
    Gives one database session to a request, and closes it when the request is done.
    """
    with request.app.state.database.session_factory() as session:
        yield session
