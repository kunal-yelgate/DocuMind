"""Qdrant client factory."""

from qdrant_client import QdrantClient


def create_qdrant_client(url: str, api_key: str = "") -> QdrantClient:
    return QdrantClient(
        url=url,
        api_key=api_key or None,
        check_compatibility=False,
    )
