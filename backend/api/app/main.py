"""WiseFlow FastAPI application entry point."""

from collections.abc import AsyncIterator
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from backend.api.app.api.router import api_router
from backend.api.app.core.config import get_settings
from backend.api.app.core.exceptions import ApplicationError, application_error_handler
from backend.api.app.core.logging import configure_logging
from backend.api.app.infrastructure.database.connection import (
    create_database_engine,
    create_session_factory,
)
from backend.api.app.infrastructure.object_storage.r2_client import create_object_storage_client
from backend.api.app.infrastructure.queue.redis_client import create_redis_client
from backend.api.app.infrastructure.vector_store.qdrant_client import create_qdrant_client
from backend.api.app.middleware.request_context import RequestContextMiddleware


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncIterator[None]:
    settings = get_settings()
    app.state.settings = settings
    app.state.database_engine = create_database_engine(settings.database_url)
    app.state.session_factory = create_session_factory(app.state.database_engine)
    app.state.redis_client = create_redis_client(settings.redis_url)
    app.state.qdrant_client = create_qdrant_client(
        settings.qdrant_url,
        settings.qdrant_api_key,
    )
    app.state.object_storage_client = create_object_storage_client(
        settings.s3_endpoint_url,
        settings.s3_region,
        settings.s3_access_key_id,
        settings.s3_secret_access_key,
    )
    yield
    app.state.database_engine.dispose()


configure_logging()
settings = get_settings()
app = FastAPI(
    title=settings.app_name,
    version="0.1.0",
    debug=settings.debug,
    lifespan=lifespan,
)
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origin_list,
    allow_credentials=True,
    allow_methods=["GET", "POST", "PUT", "PATCH", "DELETE", "OPTIONS"],
    allow_headers=["Authorization", "Content-Type", "X-Request-ID"],
)
app.add_middleware(RequestContextMiddleware)
app.add_exception_handler(ApplicationError, application_error_handler)
app.include_router(api_router)
