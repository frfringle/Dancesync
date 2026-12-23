import numpy as np
from app.cv.scoring import grade, score_alignment, limb_directions


def make_landmarks():
    return np.random.default_rng(0).random((10, 33, 4))


def test_grade_edges():
    grades = [95, 94.99, 85, 75, 65, 64.99]
    expected = list("SAABCD")

    assert [grade(i) for i in grades] == expected

def test_perfect_match():
    landmarks = make_landmarks()  # (10, 33, 4)
    path = np.stack([np.arange(10), np.arange(10)], axis=1)  # (10, 2): [[0,0], [1,1], ...]
    result = score_alignment(landmarks, landmarks, path)  # dict of scores
    for name in ["overall", "arms", "legs", "core"]:
        np.testing.assert_allclose(result[name], 100, atol=1e-3)
    assert result["grade"] == "S"

def test_leg_direction():
    landmarks = make_landmarks()  # (10, 33, 4)
    path = np.stack([np.arange(10), np.arange(10)], axis=1)  # (10, 2): [[0,0], [1,1], ...]
    flipped = landmarks.copy()
    hip = flipped[:, [23], :2]
    leg = flipped[:, [25, 27], :2]
    flipped[:, [25, 27], :2] = 2 * hip-leg
    result = score_alignment(landmarks, flipped, path)
    np.testing.assert_allclose(result["arms"], 100, atol=1e-3)
    np.testing.assert_allclose(result["legs"], 4 / 6 * 100, atol=1e-3)

def test_shape():
    assert limb_directions(make_landmarks()).shape == (10, 8, 2)

def test_length():
    np.testing.assert_allclose(np.linalg.norm(limb_directions(make_landmarks()), axis=2),1)