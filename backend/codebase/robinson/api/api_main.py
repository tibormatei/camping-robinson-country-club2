import logging
from collections.abc import AsyncGenerator
from contextlib import asynccontextmanager
from typing import Annotated

from fastapi import Depends, FastAPI
from sqlalchemy import text
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session

from robinson.api.dependencies import get_db_session
from robinson.api.error_responses import ErrorResponses
from robinson.api.impl.rental import router as rental_router
from robinson.config.loader import get_config
from robinson.services.database.database import Database


def create_app() -> FastAPI:
    """
    Builds the FastAPI app from the current config (the environment variables).

    app = create_app()
    """

    # Init
    api_prefix: str = get_config().boot.app.api.prefix
    swagger_enabled: bool = get_config().boot.app.swagger.enabled

    # Lifespan function for initialization and cleanup
    @asynccontextmanager
    async def lifespan(app: FastAPI) -> AsyncGenerator[None, None]:
        # Database: it does not connect yet, the first query does
        app.state.database = Database(get_config().boot.db)
        logging.info("Application startup complete.")
        try:
            yield
        finally:
            logging.info("Application shutting down...")
            app.state.database.dispose()

    # FastAPI app initialization
    app = FastAPI(
        root_path=get_config().boot.app.api.root,
        title=get_config().boot.app.api.schema.title,
        description=get_config().boot.app.api.schema.description,
        version=get_config().boot.app.api.schema.version,
        docs_url=f"{api_prefix}/docs" if swagger_enabled else None,
        redoc_url=None,  # f"{api_prefix}/redoc" if swagger_enabled else None,
        openapi_url=f"{api_prefix}/openapi.json" if swagger_enabled else None,
        lifespan=lifespan,
        redirect_slashes=False,
    )

    @app.get(f"{api_prefix}/health", tags=["health"], summary="Application health.")
    async def health() -> dict[str, str]:
        return {"status": "ok"}

    @app.get(
        f"{api_prefix}/health/database",
        tags=["health"],
        summary="Database health.",
        responses={**ErrorResponses.DATABASE_UNAVAILABLE.response()}
    )
    def health_database(session: Annotated[Session, Depends(get_db_session)]) -> dict[str, str]:
        try:
            session.execute(text("select 1"))
        except SQLAlchemyError as sql_alchemy_error:
            raise ErrorResponses.DATABASE_UNAVAILABLE() from sql_alchemy_error
        return {"status": "ok"}

    # Routes initialization
    api_routers = [
        rental_router,
    ]

    for router in api_routers:
        app.include_router(router, prefix=api_prefix)

    return app


app = create_app()
