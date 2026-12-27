import numpy as np

from app.cv.dtw import dtw, cost_matrix, matched_frames



def test_held_pose():
    ref = np.array([[1.0], [2.0], [3.0]])
    prac = np.array([[1.0], [2.0],[2.0], [3.0]])
    total, path = dtw(cost_matrix(ref, prac))
    np.testing.assert_array_equal(path, [[0,0], [1,1], [1,2], [2, 3]])
    assert total == 0


def test_dupe_clip():
    prac = np.random.default_rng(0).random(size=(20, 8))
    total, path = dtw(cost_matrix(prac, prac))
    np.testing.assert_array_equal(path, [[i, i] for i in range(20)])
    assert total == 0

def test_late_start():
    prac = np.random.default_rng(0).random(size=(20, 8))
    late = np.concatenate([np.repeat(prac[:1], 5, axis=0), prac])
    assert dtw(cost_matrix(prac, late))[0] == 0

def test_valid_path():
    rng = np.random.default_rng(0)
    prac = rng.random(size=(20, 8))
    ref = rng.random(size=(15, 8))
    path = dtw(cost_matrix(prac, ref))[1]
    np.testing.assert_array_equal(path[0], (0, 0))
    np.testing.assert_array_equal(path[-1], (19, 14))
    assert np.all(np.diff(path, axis=0)>=0)

def test_matched_frames():
    path = np.array([[0,0], [1, 0], [2, 0], [3, 1]])
    out = matched_frames(path)
    assert out.tolist() == [1, 3]