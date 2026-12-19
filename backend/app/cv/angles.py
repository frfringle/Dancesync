import numpy as np

JOINTS = {
    "left_elbow": (11, 13, 15),
    "right_elbow": (12, 14, 16),
    "left_shoulder": (13, 11, 23),
    "right_shoulder": (14, 12, 24),
    "left_hip": (11, 23, 25),
    "right_hip": (12, 24, 26),
    "left_knee": (23, 25, 27),
    "right_knee": (24, 26, 28),
}

def joint_angle(a: np.ndarray, b: np.ndarray, c: np.ndarray) -> np.ndarray:
    """Angle at b in degrees. a, b, c are (T, 2); returns (T,)."""
    u = a - b
    v = c - b
    dot = (u * v).sum(axis=1)
    length_u = np.linalg.norm(u, axis=1)
    length_v = np.linalg.norm(v, axis=1)
    clipped = np.clip(dot / (length_u * length_v), -1, 1)
    return np.degrees(np.arccos(clipped))

def compute_angles(normalized: np.ndarray) -> np.ndarray:
    """(T,33,4) normalized landmarks -> (T,8) degrees, columns in JOINTS order."""
    angles = []
    for a, b, c in JOINTS.values():
        angles.append(joint_angle(normalized[:, a, :2], normalized[:, b, :2], normalized[:, c, :2]))
    return np.stack(angles, axis=1)