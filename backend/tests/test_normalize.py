import numpy as np

from app.cv.normalize import normalize_landmarks


def make_landmarks():
    return np.random.default_rng(0).random((10, 33, 4))


def test_hips_are_at_origin():
    landmarks = make_landmarks()
    out = normalize_landmarks(landmarks, 1080, 1920)

    assert out.shape == landmarks.shape
    hips = out[:, [23, 24], :3].mean(axis=1)
    np.testing.assert_allclose(hips, 0, atol=1e-5)

def test_scale():
    landmarks = make_landmarks()
    out = normalize_landmarks(landmarks, 1080, 1920)

    assert out.shape == landmarks.shape
    hips = out[:, [23, 24], :2].mean(axis=1)
    shoulder = out[:, [11, 12], :2].mean(axis=1)
    np.testing.assert_allclose(np.nanmedian(np.linalg.norm(shoulder-hips, axis=1)), 1, atol=1e-5)

def test_invariance():
    landmarks = make_landmarks()
    moved = landmarks.copy()
    moved[:, :, :3] = moved[:, :, :3] * .5 + .2
    out = normalize_landmarks(moved, 1080, 1920)

    np.testing.assert_allclose(out, normalize_landmarks(landmarks, 1080, 1920), atol=1e-5)

def test_missingframes():
    landmarks = make_landmarks()
    landmarks[3] = np.nan
    out = normalize_landmarks(landmarks, 1080, 1920)
    assert np.isnan(out[3]).all()
    others = np.delete(out, 3, axis=0)
    assert not np.isnan(others).any()