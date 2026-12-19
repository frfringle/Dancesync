import numpy as np

from app.cv.angles import compute_angles, joint_angle

def make_landmarks():
    return np.random.default_rng(0).random((10, 33, 4))

def test_right_angle():
    a = np.array([[1.0, 0.0]])
    b = np.array([[0.0, 0.0]])
    c = np.array([[0.0, 1.0]])
    np.testing.assert_allclose(joint_angle(a, b, c), 90, atol=1e-3)



def test_180_angle():
    a = np.array([[1.0, 0.0]])
    b = np.array([[0.0, 0.0]])
    c = np.array([[-1.0, 0]])
    np.testing.assert_allclose(joint_angle(a, b, c), 180, atol=1e-3)

def test_zero_angle():
    a = np.array([[1.0, 0.0]])
    b = np.array([[0.0, 0.0]])
    c = np.array([[1.0, 0]])
    np.testing.assert_allclose(joint_angle(a, b, c), 0, atol=1e-3)

def test_limb_length():
    a = np.array([[1.0, 0.0]])
    b = np.array([[0.0, 0.0]])
    c = np.array([[1.0, 2]])
    np.testing.assert_allclose(joint_angle(a, b, c), joint_angle(a, b, c*3), atol=1e-3)

def test_shape():
    assert compute_angles(make_landmarks()).shape == (10, 8)
def test_missing():
    landmarks = make_landmarks()
    landmarks[3] = np.nan
    out = compute_angles(landmarks)
    assert np.isnan(out[3]).all()
    others = np.delete(out, 3, axis=0)
    assert not np.isnan(others).any()