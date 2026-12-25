"""Qdrant connectivity adapter."""

from qdrant_client import QdrantClient


def create_qdrant_client(url: str, api_key: str = "") -> QdrantClient:
    kwargs: dict[str, object] = {
        "url": url,
        "timeout": 2,
        "check_compatibility": False,
    }
    if api_key:
        kwargs["api_key"] = api_key
    return QdrantClient(**kwargs)
