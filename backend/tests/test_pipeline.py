import numpy as np

from app.cv.pipeline import analyze, mirror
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

def test_notes_use_the_video_clock():
    # Same dance, but the practice has 2.5 seconds trimmed off the front.
    rng = np.random.default_rng(1)
    ref = {**fake_clip(), "landmarks": rng.random((90, 33, 4))}
    dance = rng.random((90, 33, 4))
    late = {**ref, "landmarks": dance, "first_frame": 75}
    notes = analyze(ref, late)["feedback"]
    assert notes
    assert all(2 <= note["second"] <= 5 for note in notes)
    assert notes[0]["message"].startswith(f"0:0{notes[0]['second']} ")

def test_lost_dancer():
    p = fake_clip()
    p["landmarks"][10] = np.nan
    with pytest.raises(ValueError, match="no dancer found"):
        analyze(p, p)

def test_mirror_swaps_sides():
    p = fake_clip()
    out = mirror(p)
    np.testing.assert_allclose(out["landmarks"][:, 11, 0], 1-p["landmarks"][:,12, 0])

def test_mirror_twice():
    p = fake_clip()
    out = mirror(mirror(p))
    np.testing.assert_allclose(out["landmarks"], p["landmarks"])