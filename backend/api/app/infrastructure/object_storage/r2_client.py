"""S3-compatible object storage client factory."""

import boto3  # type: ignore[import-untyped]
from botocore.client import BaseClient  # type: ignore[import-untyped]


def create_object_storage_client(
    endpoint_url: str,
    region: str,
    access_key_id: str,
    secret_access_key: str,
) -> BaseClient:
    return boto3.client(
        "s3",
        endpoint_url=endpoint_url,
        region_name=region,
        aws_access_key_id=access_key_id,
        aws_secret_access_key=secret_access_key,
    )
