"""S3/R2-compatible object storage adapter."""

from typing import Any

import boto3
from botocore.config import Config


def create_object_storage_client(
    endpoint_url: str,
    region: str,
    access_key_id: str,
    secret_access_key: str,
) -> Any:
    return boto3.client(
        "s3",
        endpoint_url=endpoint_url,
        region_name=region,
        aws_access_key_id=access_key_id,
        aws_secret_access_key=secret_access_key,
        config=Config(connect_timeout=2, read_timeout=2, retries={"max_attempts": 1}),
    )
