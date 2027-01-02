from app.cv.feedback import how_to_fix, windowed_errors, find_feedback, frame_errors
import numpy as np

def test_how_to_fix():
    assert how_to_fix("left_knee", -43.3) == "Bend your left knee less"
    assert how_to_fix("right_elbow", 43.3) == "Bend your right elbow more"
    assert how_to_fix("left_shoulder", -43.3) == "Raise your left arm more"
    assert how_to_fix("left_shoulder", 43.3) == "Raise your left arm less"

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
    assert feedback[0]["message"] == "0:01 Bend your left knee less (40° off)"
    assert error.shape == (3, 8)

def test_windows_follow_the_video_clock():
    # 45 frames were trimmed off, so the first window is only the half second from 1.5 to 2.0
    ref = np.zeros((60, 8))
    prac = np.zeros((60, 8))
    prac[:15, 0] = 50
    path = np.stack([np.arange(60), np.arange(60)], axis=1)
    errors = windowed_errors(ref, prac, path, 30, first_frame=45)
    np.testing.assert_allclose(errors[:, 0], [50, 0, 0])
    notes = find_feedback(errors, first_second=1)
    assert [note["second"] for note in notes] == [1]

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

def test_frame_errors_ignores_sign():
    ref = np.full((3, 8), 90)
    prac = np.full((3, 8), 50)
    path = np.array([[0, 0], [1, 1], [2, 2]])
    out = frame_errors(ref, prac, path)
    np.testing.assert_allclose(out, 40)

def test_frame_errors_averages_matches():
    ref = np.array([[100] * 8, [120] * 8])
    prac = np.full((1, 8), 90)
    path = np.array([[0, 0], [1, 0]])
    out = frame_errors(ref, prac, path)

    assert out.shape == (1, 8)
    assert np.all(out[0, :] == 20)