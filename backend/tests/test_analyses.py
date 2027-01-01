import numpy as np
from fastapi.testclient import TestClient
from app.cv.pose import frame_range
from app.main import app

client = TestClient(app)
FILES = {"ref": b"fake video", "practice": b"fake video"}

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
    result, ref_end, ref_start, prac_start = saved[0]
    assert (ref_start, prac_start, ref_end) == (0.5, 1, 1.5)
    assert (result["ref"]["first_frame"], result["prac"]["first_frame"]) == (15, 30)
    assert (len(result["ref"]["landmarks"]), len(result["prac"]["landmarks"])) == (30, 30)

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
