import numpy as np

left_shoulder, right_shoulder = 11, 12
left_hip, right_hip = 23, 24


def normalize_landmarks(landmarks: np.ndarray, width: int, height: int) -> np.ndarray:
    """(T,33,4) raw landmarks -> (T,33,4), hip-centered, in torso lengths."""
    out = landmarks.copy()
    xyz = out[:, :, :3]

    xyz = xyz * np.array([width, height, width])
    hips = xyz[:, [left_hip, right_hip]].mean(axis=1)
    shoulders = xyz[:, [left_shoulder, right_shoulder]].mean(axis=1)
    torso = (hips - shoulders)[:, :2]
    arrow_len = np.linalg.norm(torso, axis=1)
    scale = np.nanmedian(arrow_len)
    if scale == 0 or np.isnan(scale):
        raise ValueError("torso length is missing or is zero")

    out[:, :, :3] = (xyz - hips[:, None, :]) / scale

    return out