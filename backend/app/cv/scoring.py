import numpy as np
from app.cv.angles import compute_angles

def grade(score: float) -> str:
    """0-100 score -> 'S', 'A', 'B', 'C' or 'D'."""
    scores = {"S":95, "A":85, "B":75, "C":65, "D":0}
    for rank, bar in scores.items():
        if score >= bar:
            return rank
    return "D"

LIMBS = [
    (11, 13), (13, 15),   # left upper arm, left forearm
    (12, 14), (14, 16),   # right upper arm, right forearm
    (23, 25), (25, 27),   # left thigh, left shin
    (24, 26), (26, 28),   # right thigh, right shin
]


def limb_directions(normalized: np.ndarray) -> np.ndarray:
    """(T,33,4) normalized landmarks -> (T,8,2) unit vectors along each limb."""
    arrows = []
    for start, end in LIMBS:
        arrows.append(normalized[:, end, :2] - normalized[:, start, :2])

    stacked = np.stack(arrows, axis=1)
    lengths = np.linalg.norm(stacked, axis=2, keepdims=True)
    directions = stacked / lengths
    return directions

def score_alignment(ref: np.ndarray, prac: np.ndarray, path: np.ndarray) -> dict:
    """ref (N,33,4) and prac (M,33,4) normalized landmarks, path (K,2) from dtw.
    Returns {"overall", "arms", "legs", "core"} as 0-100, plus "grade"."""
    i, j = path[:, 0], path[:, 1]
    ref_angles = compute_angles(ref)[i]
    prac_angles = compute_angles(prac)[j]
    angle_score = np.clip(1 - abs(ref_angles - prac_angles) / 60, 0, 1)

    ref_dir = limb_directions(ref)[i]
    prac_dir = limb_directions(prac)[j]
    dot = (ref_dir * prac_dir).sum(axis=2)
    dir_score = np.clip(dot, 0, 1)

    arms = np.concatenate([angle_score[:, 0:4], dir_score[:, 0:4]], axis=1).mean() * 100
    legs = np.concatenate([angle_score[:, 6:8], dir_score[:, 4:8]], axis=1).mean() * 100
    core = angle_score[:, 4:6].mean() * 100
    overall = (arms + legs + core) / 3
    return {"overall": float(overall), "arms": float(arms), "legs": float(legs), "core": float(core), "grade": grade(overall)}


