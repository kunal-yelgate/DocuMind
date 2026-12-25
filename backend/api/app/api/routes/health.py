"""Health and readiness endpoints."""

from fastapi import APIRouter, Request
from fastapi.responses import JSONResponse
from pydantic import BaseModel
from sqlalchemy import text

router = APIRouter(tags=["system"])


class HealthResponse(BaseModel):
    status: str


class DependencyStatus(BaseModel):
    status: str
    detail: str | None = None


class ReadyResponse(BaseModel):
    status: str
    dependencies: dict[str, DependencyStatus]


@router.get("/health", response_model=HealthResponse)
async def health_check() -> HealthResponse:
    return HealthResponse(status="ok")


@router.get("/ready", response_model=ReadyResponse)
async def readiness_check(request: Request) -> ReadyResponse | JSONResponse:
    statuses: dict[str, DependencyStatus] = {}

    try:
        engine = request.app.state.database_engine
        with engine.connect() as connection:
            connection.execute(text("SELECT 1"))
        statuses["postgresql"] = DependencyStatus(status="ok")
    except Exception as exc:
        statuses["postgresql"] = DependencyStatus(status="unavailable", detail=str(exc))

    try:
        if not request.app.state.redis_client.ping():
            raise RuntimeError("Redis ping returned false")
        statuses["redis"] = DependencyStatus(status="ok")
    except Exception as exc:
        statuses["redis"] = DependencyStatus(status="unavailable", detail=str(exc))

    try:
        request.app.state.qdrant_client.get_collections()
        statuses["qdrant"] = DependencyStatus(status="ok")
    except Exception as exc:
        statuses["qdrant"] = DependencyStatus(status="unavailable", detail=str(exc))

    try:
        bucket = request.app.state.settings.s3_bucket_name
        request.app.state.object_storage_client.head_bucket(Bucket=bucket)
        statuses["object_storage"] = DependencyStatus(status="ok")
    except Exception as exc:
        statuses["object_storage"] = DependencyStatus(status="unavailable", detail=str(exc))

    response = ReadyResponse(
        status="ready" if all(item.status == "ok" for item in statuses.values()) else "degraded",
        dependencies=statuses,
    )
    if response.status != "ready":
        return JSONResponse(status_code=503, content=response.model_dump())
    return response
