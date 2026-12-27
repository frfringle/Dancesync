import numpy as np

from app.cv.normalize import normalize_landmarks
from app.cv.angles import compute_angles
from app.cv.dtw import cost_matrix, dtw, matched_frames
from app.cv.feedback import windowed_errors, find_feedback, frame_errors
from app.cv.scoring import score_alignment


def trim(clip: dict, end: float | None) -> dict:
    """Keep only the first `end` seconds. None keeps everything."""
    if end is None:
        return clip
    return {**clip, "landmarks": clip["landmarks"][:round(end*clip["fps"])]}


def analyze(ref: dict, prac: dict) -> dict:
    """Two clips -> {"scores": {...}, "feedback": [...]}"""
    if np.isnan(ref["landmarks"]).any() or np.isnan(prac["landmarks"]).any():
        raise ValueError("no dancer found in some frames")

    n_ref = normalize_landmarks(ref["landmarks"], ref["width"], ref["height"])
    n_prac = normalize_landmarks(prac["landmarks"], prac["width"], prac["height"])
    ref_angles = compute_angles(n_ref)
    prac_angles = compute_angles(n_prac)
    cost = cost_matrix(ref_angles, prac_angles)
    _, path = dtw(cost)
    score = score_alignment(n_ref, n_prac, path)
    feedback = find_feedback(windowed_errors(ref_angles, prac_angles, path, prac["fps"]))
    return {"scores": score, "feedback": feedback, "frame_errors": frame_errors(ref_angles, prac_angles, path), "matched_frames": matched_frames(path)}

