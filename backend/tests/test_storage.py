import pytest
from botocore.exceptions import NoCredentialsError
from app import storage


class FakeS3:
    """Keeps uploads in a dict instead of sending them to AWS."""
    def __init__(self):
        self.files = {}

    def upload_file(self, path, bucket, key, ExtraArgs):
        with open(path, "rb") as file:
            self.files[bucket, key] = (file.read(), ExtraArgs["ContentType"])

    def delete_object(self, Bucket, Key):
        del self.files[Bucket, Key]


@pytest.fixture
def s3(monkeypatch):
    fake = FakeS3()
    monkeypatch.setenv("S3_BUCKET", "test-bucket")
    monkeypatch.setattr(storage.boto3, "client", lambda service: fake)
    return fake

@pytest.fixture
def clip(tmp_path):
    path = tmp_path / "clip"
    path.write_bytes(b"fake video")
    return str(path)

def test_store_and_delete(s3, clip):
    key = storage.store_video(clip, "video/mp4")
    assert key.startswith("videos/")
    assert s3.files == {("test-bucket", key): (b"fake video", "video/mp4")}
    storage.delete_video(key)
    assert s3.files == {}

def test_same_video_twice_gets_two_keys(s3, clip):
    assert storage.store_video(clip, "video/mp4") != storage.store_video(clip, None)
    assert len(s3.files) == 2

def test_no_bucket_never_touches_aws(monkeypatch, clip):
    def no_aws(service):
        raise AssertionError("tried to use AWS")
    monkeypatch.delenv("S3_BUCKET", raising=False)
    monkeypatch.setattr(storage.boto3, "client", no_aws)
    key = storage.store_video(clip, "video/mp4")
    assert key.startswith("not-stored/")
    storage.delete_video(key)

def test_login_problems_count_as_s3_errors():
    assert isinstance(NoCredentialsError(), storage.S3_ERRORS)
