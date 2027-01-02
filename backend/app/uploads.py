import shutil

import cv2
from fastapi import HTTPException, UploadFile

MAX_SECONDS = 5 * 60
MAX_BYTES = 500 * 1024 * 1024


def save_upload(upload: UploadFile, path: str) -> None:
    """Copy an uploaded video to `path`, or refuse it if it's too big or too long."""
    if upload.size > MAX_BYTES:
        raise HTTPException(status_code=413, detail="video is over 500 MB")
    with open(path, "wb") as file:
        shutil.copyfileobj(upload.file, file)  # in small pieces, never the whole video in memory
    if video_seconds(path) > MAX_SECONDS + 1:  # a "5:00" video is often a few frames over
        raise HTTPException(status_code=422, detail="video is over 5 minutes")


def video_seconds(path: str) -> float:
    """How long a video is, from its header. 0 if that can't be read."""
    cap = cv2.VideoCapture(path)
    fps = cap.get(cv2.CAP_PROP_FPS)
    frames = cap.get(cv2.CAP_PROP_FRAME_COUNT)
    cap.release()
    return frames / fps if fps > 0 else 0
