import numpy as np

def grade(score: float) -> str:
    """0-100 score -> 'S', 'A', 'B', 'C' or 'D'."""
    scores = {"S":95, "A":85, "B":75, "C":65, "D":0}
    for rank, bar in scores.items():
        if score >= bar:
            return rank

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
