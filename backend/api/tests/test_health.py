"""Health endpoint tests."""

from contextlib import ExitStack

from fastapi.testclient import TestClient

from backend.api.app.main import app


class MockConnection:
    def __enter__(self) -> "MockConnection":
        return self

    def __exit__(self, *args: object) -> None:
        return None

    def execute(self, statement: object) -> None:
        del statement


class MockEngine:
    def connect(self) -> MockConnection:
        return MockConnection()

    def dispose(self) -> None:
        return None


class MockRedis:
    def ping(self) -> bool:
        return True


class MockQdrant:
    def get_collections(self) -> dict[str, str]:
        return {}


class MockObjectStorage:
    def head_bucket(self, **kwargs: object) -> dict[str, str]:
        del kwargs
        return {}


def test_health_is_live() -> None:
    with TestClient(app) as client:
        response = client.get("/api/v1/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}
    assert "x-request-id" in response.headers


def test_ready_reports_all_dependencies() -> None:
    with ExitStack() as stack:
        client = stack.enter_context(TestClient(app))
        client.app.state.database_engine = MockEngine()
        client.app.state.redis_client = MockRedis()
        client.app.state.qdrant_client = MockQdrant()
        client.app.state.object_storage_client = MockObjectStorage()
        response = client.get("/api/v1/ready")
    assert response.status_code == 200
    assert response.json()["status"] == "ready"
