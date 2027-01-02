import cv2
import numpy as np
import pytest
from botocore.exceptions import NoCredentialsError
from fastapi.testclient import TestClient
from app.cv.pose import frame_range
from app.main import app

client = TestClient(app)
FILES = {"ref": b"fake video", "practice": b"fake video"}

@pytest.fixture(autouse=True)
def no_real_bucket(monkeypatch):
    monkeypatch.delenv("S3_BUCKET", raising=False)

def fake_extract(video_path, model_path, end=None, start=None):
    rng = np.random.default_rng(0)
    first, last = frame_range(start, end, 30.0)
    return {"landmarks": rng.random((60, 33, 4))[first:last], "fps": 30.0, "width": 1080, "height": 1920, "first_frame": first}

def fake_lost_dancer(video_path, model_path, end=None, start=None):
    clip = fake_extract(video_path, model_path, end, start)
    clip["landmarks"][10] = np.nan
    return clip

def test_same_clip(monkeypatch):
    monkeypatch.setattr("app.main.save_analysis", lambda *args: 12)
    monkeypatch.setattr("app.cv.pipeline.extract_landmarks", fake_extract)
    response = client.post("/analyses", files=FILES)
    assert response.status_code == 200
    assert response.json()["scores"]["grade"] == "S"
    assert response.json()["feedback"] == []
    assert "frame_errors" not in response.json()
    assert response.json()["id"] == 12

def test_lost_dancer(monkeypatch):
    monkeypatch.setattr("app.cv.pipeline.extract_landmarks", fake_lost_dancer)
    response = client.post("/analyses", files=FILES)
    assert response.status_code == 422
    assert "no dancer found" in response.json()["detail"]

def test_missing_practice():
    response = client.post("/analyses", files={"ref": b"fake video"})
    assert response.status_code == 422

def test_zero_end():
    response = client.post("/analyses", files=FILES, data={"ref_end": "0"})
    assert response.status_code == 422 and "greater than 0" in response.json()["detail"][0]["msg"]

def test_negative_start():
    response = client.post("/analyses", files=FILES, data={"prac_start": "-1"})
    assert response.status_code == 422 and "greater than or equal to 0" in response.json()["detail"][0]["msg"]

def test_start_after_end(monkeypatch):
    monkeypatch.setattr("app.cv.pipeline.extract_landmarks", fake_extract)
    response = client.post("/analyses", files=FILES, data={"ref_start": "1.5", "ref_end": "1"})
    assert response.status_code == 422
    assert response.json()["detail"] == "nothing left after trimming"

def test_start_times_are_used_and_saved(monkeypatch):
    saved = []
    monkeypatch.setattr("app.main.save_analysis", lambda *args: saved.append(args) or 12)
    monkeypatch.setattr("app.cv.pipeline.extract_landmarks", fake_extract)
    response = client.post("/analyses", files=FILES, data={"ref_start": "0.5", "prac_start": "1", "ref_end": "1.5"})
    assert response.status_code == 200
    result, ref_end, ref_start, prac_start, ref_key, prac_key = saved[0]
    assert (ref_start, prac_start, ref_end) == (0.5, 1, 1.5)
    assert (result["ref"]["first_frame"], result["prac"]["first_frame"]) == (15, 30)
    assert (len(result["ref"]["landmarks"]), len(result["prac"]["landmarks"])) == (30, 30)

def test_video_keys_are_saved(monkeypatch):
    saved = []
    monkeypatch.setattr("app.cv.pipeline.extract_landmarks", fake_extract)
    monkeypatch.setattr("app.main.store_video", lambda path, content_type: "videos/" + path.split("/")[-1])
    monkeypatch.setattr("app.main.save_analysis", lambda *args: saved.append(args) or 12)
    assert client.post("/analyses", files=FILES).status_code == 200
    assert saved[0][-2:] == ("videos/ref", "videos/prac")

def test_failed_upload_saves_nothing(monkeypatch):
    """The second upload fails, so the first video has to be deleted again."""
    saved, deleted = [], []
    def store(path, content_type):
        if path.endswith("prac"):
            raise NoCredentialsError()
        return "videos/ref"
    monkeypatch.setattr("app.cv.pipeline.extract_landmarks", fake_extract)
    monkeypatch.setattr("app.main.store_video", store)
    monkeypatch.setattr("app.main.delete_video", deleted.append)
    monkeypatch.setattr("app.main.save_analysis", lambda *args: saved.append(args))
    response = client.post("/analyses", files=FILES)
    assert response.status_code == 502
    assert response.json()["detail"] == "could not store the videos"
    assert (saved, deleted) == ([], ["videos/ref"])

def test_failed_save_deletes_both_videos(monkeypatch):
    deleted = []
    def broken_database(*args):
        raise RuntimeError("database is down")
    monkeypatch.setattr("app.cv.pipeline.extract_landmarks", fake_extract)
    monkeypatch.setattr("app.main.store_video", lambda path, content_type: "videos/" + path.split("/")[-1])
    monkeypatch.setattr("app.main.delete_video", deleted.append)
    monkeypatch.setattr("app.main.save_analysis", broken_database)
    with pytest.raises(RuntimeError):
        client.post("/analyses", files=FILES)
    assert deleted == ["videos/ref", "videos/prac"]

def test_too_big(monkeypatch):
    monkeypatch.setattr("app.uploads.MAX_BYTES", 5)
    response = client.post("/analyses", files=FILES)
    assert response.status_code == 413
    assert response.json()["detail"] == "video is over 500 MB"

@pytest.mark.parametrize("seconds, allowed", [(300, True), (303, False)])
def test_five_minute_limit(monkeypatch, tmp_path, seconds, allowed):
    """A real (tiny) video file at 1 frame per second, so the length is read for real."""
    path = str(tmp_path / "long.avi")
    writer = cv2.VideoWriter(path, cv2.VideoWriter_fourcc(*"MJPG"), 1, (32, 32))
    for _ in range(seconds):
        writer.write(np.zeros((32, 32, 3), np.uint8))
    writer.release()
    monkeypatch.setattr("app.main.save_analysis", lambda *args: 12)
    monkeypatch.setattr("app.cv.pipeline.extract_landmarks", fake_extract)
    with open(path, "rb") as video:
        response = client.post("/analyses", files={"ref": b"fake video", "practice": video})
    assert response.status_code == (200 if allowed else 422)
    if not allowed:
        assert response.json()["detail"] == "video is over 5 minutes"

def test_read_analysis(monkeypatch):
    row = {"id": 12, "status": "done", "overall_score": 78.52, "grade": "B",
           "created_at": "2026-12-27T12:00:00Z",
           "arms_score": 64.97, "legs_score": 89.58, "core_score": 81.01,
           "feedback": [{"second": 3, "joint": "right_elbow", "error": -37.2, "message": "a note"}]}
    monkeypatch.setattr("app.main.get_analysis", lambda analysis_id: row)
    response = client.get("/analyses/12")
    assert response.status_code == 200
    assert response.json()["grade"] == "B"
    assert response.json()["arms_score"] == 64.97
    assert response.json()["feedback"][0]["joint"] == "right_elbow"

def test_read_missing_analysis(monkeypatch):
    monkeypatch.setattr("app.main.get_analysis", lambda analysis_id: None)
    response = client.get("/analyses/999")
    assert response.status_code == 404
