import numpy as np

from app.cv.pipeline import analyze, trim
import pytest


def fake_clip():
    rng = np.random.default_rng(0)
    return {"landmarks": rng.random((60, 33, 4)), "fps": 30.0, "width": 1080, "height": 1920}

def test_perfect_copy():
    p = fake_clip()
    tested = analyze(p, p)
    scores = tested["scores"]
    np.testing.assert_allclose(scores["overall"], 100)
    assert scores["grade"] == "S"
    assert tested["feedback"] == []

def test_trim():
    p = fake_clip()
    trimmed = trim(p, 1.0)
    assert trimmed["landmarks"].shape[0] == 30
    assert p["landmarks"].shape[0] == 60

def test_no_trim():
    p = fake_clip()
    trimmed = trim(p, None)
    assert trimmed["landmarks"].shape[0] == 60

def test_lost_dancer():
    p = fake_clip()
    p["landmarks"][10] = np.nan
    with pytest.raises(ValueError, match="no dancer found"):
        analyze(p, p)
