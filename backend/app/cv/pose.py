from mediapipe.tasks.python import vision, BaseOptions
import mediapipe as mp
import cv2
import numpy as np



def extract_landmarks(video_path: str, model_path: str) -> dict:
    """Returns {"landmarks": (T,33,4) float32, "timestamps_ms": (T,), "fps": float}"""
    options = vision.PoseLandmarkerOptions(num_poses=1, running_mode=vision.RunningMode.VIDEO,
                                           base_options=BaseOptions(model_asset_path=model_path))
    cap = cv2.VideoCapture(video_path)
    frame_index = 0
    fps = cap.get(cv2.CAP_PROP_FPS)
    timestamps = []
    frames = []

    if not cap.isOpened():
        raise ValueError("Could not open video source")
    try:
        with vision.PoseLandmarker.create_from_options(options) as landmarker:
            while True:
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
    return {"landmarks": np.array(frames, dtype=np.float32), "timestamps_ms": np.array(timestamps), "fps": fps, "width":w, "height":h}