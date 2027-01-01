import numpy as np
from app.cv.angles import JOINTS

def windowed_errors(ref_angles: np.ndarray, prac_angles: np.ndarray, path: np.ndarray, fps: float,
                    first_frame: int = 0) -> np.ndarray:
    """Signed practice - reference angle error, averaged per second of practice: (W,8).
    Seconds follow the video's own clock, so first_frame is how many frames were trimmed off the front."""
    i, j = path[:, 0], path[:, 1]
    diff = prac_angles[j] - ref_angles[i]
    seconds = ((j + first_frame)/fps).astype(int)
    ang = []
    for s in range(seconds.min(), seconds.max() + 1):
        ang.append(diff[seconds == s].mean(axis=0))
    return np.stack(ang)

def describe(joint: str, error: float) -> str:
    """('left_knee', -43.3) -> 'left knee about 43° too bent'"""
    joint_name = joint.replace("_", " ")
    if "shoulder" in joint:
        return f'{joint_name.split()[0]} arm about {round(abs(error))}° too {"close to" if error < 0 else "far from"} your body'
    else:
        return f'{joint_name} about {round(abs(error))}° too {"bent" if error < 0 else "straight"}'

def find_feedback(errors: np.ndarray, min_error: float = 30, top: int = 5, first_second: int = 0) -> list[dict]:
    """(W,8) errors -> up to `top` notes, in time order. Row 0 is `first_second` of the video."""
    ret = []
    for second, row in enumerate(errors, start=first_second):
        worst = np.argmax(np.abs(row))
        error = row[worst]
        joint = list(JOINTS)[worst]
        if abs(error) < min_error:
            continue
        else:
            ret.append({"second":second, "joint":joint, "error":error, "message":f"{second // 60}:{second % 60:02d} {describe(joint, error)}"})

    ret = sorted(ret, key=lambda x: abs(x["error"]), reverse=True)[:top]
    return sorted(ret, key=lambda x: x["second"])

def frame_errors(ref_angles: np.ndarray, prac_angles: np.ndarray, path: np.ndarray) -> np.ndarray:
    """Average size of the error at each practice frame: (M,8)."""
    i, j = path[:, 0], path[:, 1]
    diff = np.abs(prac_angles[j] - ref_angles[i])
    out = np.zeros((len(prac_angles), 8))
    for k in range(len(prac_angles)):
        out[k] = diff[j == k].mean(axis=0)
    return out

