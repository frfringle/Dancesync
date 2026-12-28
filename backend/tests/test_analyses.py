import numpy as np
from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)
FILES = {"ref": b"fake video", "practice": b"fake video"}

def fake_extract(video_path, model_path):
    rng = np.random.default_rng(0)
    return {"landmarks": rng.random((60, 33, 4)), "fps": 30.0, "width": 1080, "height": 1920}

def fake_lost_dancer(video_path, model_path):
    clip = fake_extract(video_path, model_path)
    clip["landmarks"][10] = np.nan
    return clip

def test_same_clip(monkeypatch):
    monkeypatch.setattr("app.main.save_analysis", lambda result, ref_end=None: 12)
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
