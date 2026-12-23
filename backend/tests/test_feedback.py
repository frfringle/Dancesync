from app.cv.feedback import describe, windowed_errors, find_feedback
import numpy as np

def test_direction():
    assert "too bent" in describe("left_knee", -43.3)
    assert "too straight" in describe("left_knee", 43.3)

def test_right_sec():
    ref = np.full((90, 8), 90)
    prac = ref.copy()
    prac[30:60, 6] -= 40
    error = windowed_errors(ref_angles=ref, prac_angles=prac, path = np.stack([np.arange(90),np.arange(90)], axis=1), fps=30)
    feedback = find_feedback(error)
    assert len(feedback) == 1
    assert feedback[0]["second"] == 1
    assert feedback[0]["joint"] == "left_knee"
    assert feedback[0]["error"] == -40
    assert error.shape == (3, 8)

def test_no_mistakes():
    ref = np.full((90, 8), 90)
    error = windowed_errors(ref_angles=ref, prac_angles=ref, path=np.stack([np.arange(90), np.arange(90)], axis=1),
                            fps=30)
    feedback = find_feedback(error)
    assert feedback == []

def test_limit_order():
    errors = np.zeros((10, 8))
    errors[:, 6] = [50, -95, 35, 60, 70, -45, 31, 82, 90, 55]
    feedback = find_feedback(errors)
    assert [note["second"] for note in feedback] == [1, 3, 4, 7, 8]
