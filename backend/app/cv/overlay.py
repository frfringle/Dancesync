import numpy as np
from app.cv.scoring import LIMBS
from app.cv.angles import JOINTS
from app.cv.feedback import how_to_fix
import cv2, subprocess

# OpenCV colors are blue, green, red
WHITE = (255, 255, 255)
HIGHLIGHT = (0, 120, 255)  # orange

def add_label(frame: np.ndarray, text: str) -> None:
    """Write outlined text in the top-left corner, in place."""
    cv2.putText(frame, text, (20, 50), cv2.FONT_HERSHEY_SIMPLEX, 1.2, (0, 0, 0), 8)
    cv2.putText(frame, text, (20, 50), cv2.FONT_HERSHEY_SIMPLEX, 1.2, (255, 255, 255), 3)

def current_note(notes: list[dict], seconds: float, hold: float = 1) -> dict | None:
    """The newest note that started less than `hold` seconds ago, if there is one."""
    started = [note for note in notes if note["second"] <= seconds < note["second"] + hold]
    return max(started, key=lambda note: note["second"], default=None)

def draw_skeleton(frame: np.ndarray, landmarks: np.ndarray, joint: str | None = None) -> None:
    """Draw a plain white skeleton onto one frame, in place. `joint` is the one to fix: it and its bones stand out."""
    points = (landmarks[:, :2] * (frame.shape[1], frame.shape[0])).astype(int)
    size = frame.shape[1] / 1080  # so it looks the same on small and large videos
    thin, thick, dot = [max(1, round(pixels * size)) for pixels in (5, 14, 24)]
    for a, b in LIMBS + [(11, 12), (11, 23), (12, 24), (23, 24)]:
        cv2.line(frame, points[a].tolist(), points[b].tolist(), WHITE, thin, cv2.LINE_AA)
    if joint:
        a, middle, b = [points[index].tolist() for index in JOINTS[joint]]
        cv2.line(frame, a, middle, HIGHLIGHT, thick, cv2.LINE_AA)
        if "shoulder" not in joint:  # its second line is the side of the torso, which isn't what moves
            cv2.line(frame, middle, b, HIGHLIGHT, thick, cv2.LINE_AA)
        cv2.circle(frame, middle, dot, WHITE, -1, cv2.LINE_AA)
        cv2.circle(frame, middle, round(dot * 0.7), HIGHLIGHT, -1, cv2.LINE_AA)

def draw_caption(frame: np.ndarray, text: str) -> None:
    """Write text in a dark box near the top of the frame, in place."""
    height, width = frame.shape[:2]
    font, scale = cv2.FONT_HERSHEY_DUPLEX, width / 1080 * 1.8
    thickness = max(1, round(scale * 2))
    (text_width, text_height), _ = cv2.getTextSize(text, font, scale, thickness)
    x, y = (width - text_width) // 2, round(height * 0.13)
    pad = round(text_height * 0.7)
    cv2.rectangle(frame, (x - pad, y - text_height - pad), (x + text_width + pad, y + pad), (30, 20, 16), -1)
    cv2.putText(frame, text, (x, y), font, scale, WHITE, thickness, cv2.LINE_AA)

def render_overlay(video_path: str, out_path: str, landmarks: np.ndarray, notes: list[dict], first_frame: int = 0) -> None:
    """Draw the skeleton on every analyzed frame, and show each note when it happens.
    `landmarks` starts at first_frame of the video. Notes use the video's own clock."""
    cap = cv2.VideoCapture(video_path)
    if not cap.isOpened():
        raise ValueError("Could not open video")
    width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
    height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
    fps = cap.get(cv2.CAP_PROP_FPS)
    writer = cv2.VideoWriter(out_path, cv2.VideoWriter_fourcc(*"avc1"), fps, (width, height))
    if not writer.isOpened():
        raise ValueError("Could not open writer")
    try:
        if first_frame > 0:
            cap.set(cv2.CAP_PROP_POS_FRAMES, first_frame)  # skip the part that was trimmed off
        for k in range(len(landmarks)):
            ok, frame = cap.read()
            if not ok:
                break
            seconds = (first_frame + k) / fps
            note = current_note(notes, seconds)
            draw_skeleton(frame, landmarks[k], note["joint"] if note else None)
            caption = current_note(notes, seconds, hold=2)  # one second is too short to read
            if caption:
                draw_caption(frame, how_to_fix(caption["joint"], caption["error"]))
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
