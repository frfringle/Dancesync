import os
from uuid import uuid4

import boto3
from boto3.exceptions import Boto3Error
from botocore.exceptions import BotoCoreError, ClientError

# Everything boto3 can raise: no login, no network, no permission, failed upload
S3_ERRORS = (Boto3Error, BotoCoreError, ClientError)


def store_video(path: str, content_type: str | None) -> str:
    """Upload a video to the private S3 bucket and return its key.
    Without S3_BUCKET set, nothing is uploaded and the key says so."""
    bucket = os.environ.get("S3_BUCKET")
    if not bucket:
        return f"not-stored/{uuid4()}"
    key = f"videos/{uuid4()}"  # never the user's file name: those repeat and can be private
    extra = {"ContentType": content_type or "application/octet-stream"}
    boto3.client("s3").upload_file(path, bucket, key, ExtraArgs=extra)
    return key


def delete_video(key: str) -> None:
    """Remove a stored video. Does nothing for a video that was never uploaded."""
    if not key.startswith("not-stored/"):
        boto3.client("s3").delete_object(Bucket=os.environ["S3_BUCKET"], Key=key)
