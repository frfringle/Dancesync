import numpy as np
from app.cv.overlay import draw_skeleton, joint_color, fit_height, matching_ref_frame

def test_color():
    assert joint_color(14) == (0, 200, 0)
    assert joint_color(15) == (0, 215, 215)
    assert joint_color(30) == (0, 0, 255)

def test_draw_skeleton():
    landmarks = np.full((33, 4), 0.5)

    frame = np.zeros((200, 100, 3), dtype=np.uint8)
    draw_skeleton(frame, landmarks, np.full(8, 90))
    assert frame[100, 50].tolist() == [0, 0, 255]

    frame = np.zeros((200, 100, 3), dtype=np.uint8)   # fresh black picture
    draw_skeleton(frame, landmarks, np.zeros(8))      # no errors
    assert frame[100, 50].tolist() == [0, 200, 0]

def test_fit_height():
    frame = np.zeros((200, 100, 3), dtype=np.uint8)
    out = fit_height(frame, 50)
    assert out.shape == (50, 25, 3)

def test_matching_ref_frame():
    assert matching_ref_frame(120, 60, 30, 0) == 60
    assert matching_ref_frame(48, 24, 30, 0) == 60
    assert matching_ref_frame(0, 30, 30, 0.5) == 15