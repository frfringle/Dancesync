import numpy as np
from app.cv.scoring import LIMBS
from app.cv.angles import JOINTS
import cv2


def joint_color(error: float) -> tuple[int, int, int]:
    """Under 15 degrees green, under 30 yellow, otherwise red."""
    colors = {
        15: (0, 200, 0),
        30: (0, 215, 215),
    }
    for err, color in colors.items():
        if error < err:
            return color
    return 0, 0, 255

def draw_skeleton(frame: np.ndarray, landmarks: np.ndarray, errors: np.ndarray) -> None:
    """Draw bones and colored joints onto one frame, in place."""
    points = (landmarks[:, :2] * (frame.shape[1], frame.shape[0])).astype(int)
    for limb in LIMBS + [(11, 12), (11, 23), (12, 24), (23, 24)]:
        cv2.line(frame, points[limb[0]].tolist(), points[limb[1]].tolist(), (255, 255, 255), 6)
    for col, (_, middle, _) in enumerate(JOINTS.values()):
        cv2.circle(frame, points[middle].tolist(), 12, joint_color(errors[col]), -1)

def render_overlay(video_path: str, out_path: str, landmarks: np.ndarray, errors: np.ndarray) -> None:
    cap = cv2.VideoCapture(video_path)
    if not cap.isOpened():
        raise ValueError("Could not open video")
    width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
    height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
    writer = cv2.VideoWriter(out_path, cv2.VideoWriter_fourcc(*"avc1"), cap.get(cv2.CAP_PROP_FPS), (width, height))
    if not writer.isOpened():
        raise ValueError("Could not open writer")
    try:
        for k in range(len(errors)):
            ok, frame = cap.read()
            if not ok:
                break
            draw_skeleton(frame, landmarks[k], errors[k])
            writer.write(frame)
    finally:
        cap.release()
        writer.release()
