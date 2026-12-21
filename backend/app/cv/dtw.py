import numpy as np


def cost_matrix(ref: np.ndarray, prac: np.ndarray) -> np.ndarray:
    """(N,8) and (M,8) angles -> (N,M) average angle difference in degrees."""
    return np.abs(ref[:, None, :] - prac[None, :, :]).mean(axis=2)