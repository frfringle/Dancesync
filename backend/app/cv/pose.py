from mediapipe.tasks.python import vision, BaseOptions
import mediapipe as mp
import cv2
import numpy as np


def frame_range(start: float | None, end: float | None, fps: float) -> tuple[int, int | None]:
    """Seconds -> (first frame to keep, first frame after the end). None means the end of the video."""
    first = round((start or 0) * fps)
    last = None if end is None else round(end * fps)
    if last is not None and last <= first:
        raise ValueError("nothing left after trimming")
    return first, last

def extract_landmarks(video_path: str, model_path: str, end: float | None = None, start: float | None = None) -> dict:
    """Find the dancer in every frame from `start` to `end` (seconds). Other frames are never processed.
    Returns {"landmarks": (T,33,4) float32, "timestamps_ms": (T,), "fps": float, "width", "height",
    "first_frame": frames skipped at the front, "duration": seconds in the whole video}"""
    options = vision.PoseLandmarkerOptions(num_poses=1, running_mode=vision.RunningMode.VIDEO,
                                           base_options=BaseOptions(model_asset_path=model_path))
    cap = cv2.VideoCapture(video_path)
    fps = cap.get(cv2.CAP_PROP_FPS)
    timestamps = []
    frames = []

    if not cap.isOpened():
        raise ValueError("Could not open video source")
    try:
        first, last = frame_range(start, end, fps)
        total = cap.get(cv2.CAP_PROP_FRAME_COUNT)
        if first > 0:
            cap.set(cv2.CAP_PROP_POS_FRAMES, first)  # jump straight to the start
        frame_index = first
        with vision.PoseLandmarker.create_from_options(options) as landmarker:
            while last is None or frame_index < last:
                ok, frame = cap.read()

                if not ok:
                    break
                h, w = frame.shape[:2]
                ti = int(frame_index * 1000 / fps)
                timestamps.append(ti)
                image = mp.Image(image_format=mp.ImageFormat.SRGB, data=cv2.cvtColor(frame, cv2.COLOR_BGR2RGB))
                result = landmarker.detect_for_video(image, timestamp_ms=ti)
                if result.pose_landmarks:
                    frames.append([(res.x, res.y, res.z, res.visibility) for res in result.pose_landmarks[0]])
                else:
                    frames.append(np.full((33, 4), np.nan))
                frame_index += 1
    finally:
        cap.release()
    if not frames:
        raise ValueError("nothing left after trimming")
    # Some files don't say how many frames they have, so never go below what we read.
    duration = max(total, frame_index) / fps
    return {"landmarks": np.array(frames, dtype=np.float32), "timestamps_ms": np.array(timestamps), "fps": fps,
            "width": w, "height": h, "first_frame": first, "duration": duration}
