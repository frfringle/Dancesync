import numpy as np

from app.cv.pose import extract_landmarks
from app.cv.normalize import normalize_landmarks
from app.cv.angles import compute_angles
from app.cv.dtw import cost_matrix, dtw, matched_frames
from app.cv.feedback import windowed_errors, find_feedback, frame_errors
from app.cv.scoring import score_alignment

# Landmark order after swapping every left/right pair
MIRROR_ORDER = [0, 4, 5, 6, 1, 2, 3, 8, 7, 10, 9, 12, 11, 14, 13, 16, 15,
                18, 17, 20, 19, 22, 21, 24, 23, 26, 25, 28, 27, 30, 29, 32, 31]

def mirror(clip: dict) -> dict:
    """Flip a clip left to right, like a mirror."""
    flipped = clip["landmarks"][:, MIRROR_ORDER]
    flipped[:, :, 0] = 1-flipped[:, :, 0]
    return {**clip, "landmarks": flipped}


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

def analyze_videos(ref_path, prac_path, model_path, ref_end=None, prac_end=None, mirror_ref=False) -> dict:
    """Two video files -> analyze() results, plus the two extracted clips."""
    extracted_ref = extract_landmarks(video_path=ref_path, model_path=model_path)
    extracted_prac = extract_landmarks(video_path=prac_path, model_path=model_path)
    trimmed_ref = trim(extracted_ref, ref_end)
    if mirror_ref:
        trimmed_ref = mirror(trimmed_ref)
    trimmed_prac = trim(extracted_prac, prac_end)

    analyzed = analyze(trimmed_ref, trimmed_prac)
    return {**analyzed, "ref": extracted_ref, "prac": extracted_prac}