import numpy as np
from app.cv.scoring import LIMBS
from app.cv.angles import JOINTS
import cv2, subprocess

def add_label(frame: np.ndarray, text: str) -> None:
    """Write outlined text in the top-left corner, in place."""
    cv2.putText(frame, text, (20, 50), cv2.FONT_HERSHEY_SIMPLEX, 1.2, (0, 0, 0), 8)
    cv2.putText(frame, text, (20, 50), cv2.FONT_HERSHEY_SIMPLEX, 1.2, (255, 255, 255), 3)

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

def render_overlay(video_path: str, out_path: str, landmarks: np.ndarray, errors: np.ndarray, first_frame: int = 0) -> None:
    """Draw the skeleton on every analyzed frame. Both arrays start at first_frame of the video."""
    cap = cv2.VideoCapture(video_path)
    if not cap.isOpened():
        raise ValueError("Could not open video")
    width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
    height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
    writer = cv2.VideoWriter(out_path, cv2.VideoWriter_fourcc(*"avc1"), cap.get(cv2.CAP_PROP_FPS), (width, height))
    if not writer.isOpened():
        raise ValueError("Could not open writer")
    try:
        if first_frame > 0:
            cap.set(cv2.CAP_PROP_POS_FRAMES, first_frame)  # skip the part that was trimmed off
        for k in range(len(errors)):
            ok, frame = cap.read()
            if not ok:
                break
            draw_skeleton(frame, landmarks[k], errors[k])
            writer.write(frame)
    finally:
        cap.release()
        writer.release()

def fit_height(frame: np.ndarray, height: int = 960) -> np.ndarray:
    """Resize a frame to this height, keeping its proportions."""
    return cv2.resize(frame, (int(frame.shape[1] * height/frame.shape[0]), height))

def scaled_width(cap: cv2.VideoCapture, height: int = 960) -> int:
    return int(cap.get(cv2.CAP_PROP_FRAME_WIDTH) * height / cap.get(cv2.CAP_PROP_FRAME_HEIGHT))

def matching_ref_frame(k: int, fps: float, ref_fps: float, offset: float) -> int:
    """Which reference frame belongs next to overlay frame k."""
    return round((k / fps + offset) * ref_fps)

def stitch(ref_path: str, overlay_path: str, out_path: str, offset: float, mirror: bool=False) -> None:
    """Put the reference next to the overlay video, starting `offset` seconds into the reference."""
    cap_ref = cv2.VideoCapture(ref_path)
    cap_overlay = cv2.VideoCapture(overlay_path)

    if not cap_ref.isOpened():
        raise ValueError("Could not open ref video")
    if not cap_overlay.isOpened():
        raise ValueError("Could not open overlay video")

    writer = cv2.VideoWriter(out_path, cv2.VideoWriter_fourcc(*"avc1"), cap_overlay.get(cv2.CAP_PROP_FPS), (scaled_width(cap_ref) + scaled_width(cap_overlay), 960))

    if not writer.isOpened():
        raise ValueError("Could not open writer")

    fps = cap_overlay.get(cv2.CAP_PROP_FPS)
    ref_fps = cap_ref.get(cv2.CAP_PROP_FPS)
    ref_pos = -1  # last reference frame we read
    k = 0  # your frame number
    ok_ref = True
    try:
        while True:
            ok_overlay, frame_overlay = cap_overlay.read()
            while ok_ref and ref_pos < matching_ref_frame(k, fps, ref_fps, offset):
                ok_ref, frame_ref = cap_ref.read()
                ref_pos += 1
            if not ok_ref or not ok_overlay:
                break
            k += 1

            left = fit_height(frame_ref)
            right = fit_height(frame_overlay)
            if mirror:
                left = cv2.flip(left, 1)
            add_label(left, "Reference")
            add_label(right, "You")
            writer.write(np.hstack([left, right]))
    finally:
        cap_ref.release()
        cap_overlay.release()
        writer.release()

def add_audio(video_path: str, audio_path: str, out_path: str, start: float = 0) -> None:
    """Copy the sound from audio_path, beginning at `start` seconds, onto video_path."""
    subprocess.run(["ffmpeg", "-y", "-v", "error",
                    "-i", video_path, "-ss", str(start), "-i", audio_path,
                    "-map", "0:v", "-map", "1:a?",
                    "-c:v", "copy", "-c:a", "aac", "-shortest", out_path], check=True)
