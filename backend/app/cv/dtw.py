import numpy as np


def cost_matrix(ref: np.ndarray, prac: np.ndarray) -> np.ndarray:
    """(N,8) and (M,8) angles -> (N,M) average angle difference in degrees."""
    return np.abs(ref[:, None, :] - prac[None, :, :]).mean(axis=2)

def dtw(cost: np.ndarray) -> tuple[float, np.ndarray]:
    """Returns (total cost, path), where path is (K,2) rows of [ref_frame, prac_frame]."""
    n, m = cost.shape
    d = np.full((n + 1, m + 1), np.inf)
    d[0, 0] = 0

    for i in range(1, n + 1):
        for j in range(1, m + 1):
            d[i, j] = cost[i-1, j-1]
            diag = d[i - 1, j - 1]
            up = d[i - 1, j]
            left = d[i, j - 1]
            d[i, j] += min(diag, up, left)

    path = []
    i, j = n, m
    while i > 0 and j > 0:
        path.append((i-1, j-1))

        options = [(i-1, j-1), (i-1, j), (i, j-1)]
        i, j = min(options, key=lambda x: d[x])
    path = np.array(path[::-1])


    return d[n, m], path

def matched_frames(path: np.ndarray) -> np.ndarray:
    """For each practice frame, the reference frame to show next to it: (M,)."""
    i, j = path[:, 0], path[:, 1]
    result = []
    for k in range(j.max() + 1):
        result.append(int(np.median(i[j==k])))
    return np.array(result)
