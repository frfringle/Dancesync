import numpy as np
from app.cv.overlay import HIGHLIGHT, current_note, draw_caption, draw_skeleton, fit_height, matching_ref_frame

NOTES = [{"second": 4, "joint": "left_elbow", "error": -60}, {"second": 5, "joint": "right_knee", "error": 45}]

def test_current_note():
    assert current_note(NOTES, 3.9) is None
    assert current_note(NOTES, 4.0)["joint"] == "left_elbow"
    assert current_note(NOTES, 4.9)["joint"] == "left_elbow"
    assert current_note(NOTES, 5.0)["joint"] == "right_knee"
    assert current_note(NOTES, 6.0) is None
    assert current_note([], 4.0) is None

def test_newest_note_wins_when_held_longer():
    assert current_note(NOTES, 5.5, hold=2)["joint"] == "right_knee"
    assert current_note(NOTES, 6.5, hold=2)["joint"] == "right_knee"

def test_only_the_joint_to_fix_is_highlighted():
    landmarks = np.zeros((33, 4))
    landmarks[:, 0] = np.linspace(0.1, 0.9, 33)  # every point gets its own spot
    landmarks[:, 1] = np.tile([0.2, 0.5, 0.8], 11)
    frame = np.zeros((400, 400, 3), dtype=np.uint8)
    draw_skeleton(frame, landmarks)
    assert not (frame == HIGHLIGHT).all(axis=2).any()

    draw_skeleton(frame, landmarks, "left_elbow")
    x, y = (landmarks[:, :2] * 400).astype(int).T
    assert frame[y[13], x[13]].tolist() == list(HIGHLIGHT)      # left elbow
    assert frame[y[14], x[14]].tolist() != list(HIGHLIGHT)      # right elbow

def test_shoulder_highlights_the_arm_not_the_torso():
    landmarks = np.zeros((33, 4))
    landmarks[[11, 13, 23], :2] = [[0.5, 0.2], [0.9, 0.2], [0.5, 0.9]]  # shoulder, elbow, hip
    frame = np.zeros((400, 400, 3), dtype=np.uint8)
    draw_skeleton(frame, landmarks, "left_shoulder")
    assert frame[80, 280].tolist() == list(HIGHLIGHT)       # halfway along the upper arm
    assert frame[220, 200].tolist() == [255, 255, 255]      # halfway down the torso

def test_caption_fits_in_the_frame():
    for text in ("Bend your right elbow more", "Raise your right arm less"):
        frame = np.zeros((1920, 1080, 3), dtype=np.uint8)
        draw_caption(frame, text)
        assert frame.any()
        assert not frame[:, :20].any() and not frame[:, -20:].any()

def test_fit_height():
    frame = np.zeros((200, 100, 3), dtype=np.uint8)
    out = fit_height(frame, 50)
    assert out.shape == (50, 25, 3)

def test_matching_ref_frame():
    assert matching_ref_frame(120, 60, 30, 0) == 60
    assert matching_ref_frame(48, 24, 30, 0) == 60
    assert matching_ref_frame(0, 30, 30, 0.5) == 15