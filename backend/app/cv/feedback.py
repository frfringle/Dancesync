import numpy as np

def windowed_errors(ref_angles: np.ndarray, prac_angles: np.ndarray, path: np.ndarray, fps: float) -> np.ndarray:
    """Signed practice - reference angle error, averaged per second of practice: (W,8)."""
    i, j = path[:, 0], path[:, 1]
    diff = prac_angles[j] - ref_angles[i]
    seconds = (j/fps).astype(int)
    ang = []
    for s in seconds.max():
        ang.append(diff[seconds == s].mean(axis=0))
    return np.stack(ang)

def describe(joint: str, error: float) -> str:
    """('left_knee', -43.3) -> 'left knee about 43° too bent'"""
    joint_name = joint.replace("_", " ")
    if "shoulder" in joint:
        return f'{joint_name.split()[0]} arm {round(abs(error))}° about too {"close to" if error < 0 else "far from"} your body'
    else:
        return f'{joint_name} {round(abs(error))}° about too {"bent" if error < 0 else "straight"}'
