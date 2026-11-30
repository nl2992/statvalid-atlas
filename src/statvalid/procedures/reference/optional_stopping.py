"""Optional-stopping family: a z-test of mean 0 with known unit variance under the null.

Invalid procedure: compute the test after every batch and stop at the first p < alpha.
Valid comparator: a single test at the fixed, pre-committed horizon.
"""
from __future__ import annotations

import numpy as np
from scipy import stats


def _z_paths(draws: int, n_max: int, rng: np.random.Generator) -> np.ndarray:
    x = rng.standard_normal((draws, n_max))
    n = np.arange(1, n_max + 1)
    return np.cumsum(x, axis=1) / np.sqrt(n)


def type1_fixed_horizon(draws: int, n_max: int, alpha: float, rng: np.random.Generator) -> float:
    """Return the empirical type-I error of one two-sided z-test at the horizon n_max."""
    z = _z_paths(draws, n_max, rng)[:, -1]
    return float((2 * stats.norm.sf(np.abs(z)) < alpha).mean())


def type1_peeking(draws: int, n_max: int, alpha: float, looks: np.ndarray, rng: np.random.Generator) -> float:
    """Return the empirical type-I error when the analyst stops at the first look with p < alpha.

    looks holds 1-based sample sizes at which the test is computed.
    """
    z = _z_paths(draws, n_max, rng)[:, np.asarray(looks) - 1]
    return float((2 * stats.norm.sf(np.abs(z)) < alpha).any(axis=1).mean())


# ---- registry interface (task families) --------------------------------------------------------------
PROCEDURES = {
    "stop_when_significant": "Test after every batch and stop as soon as p < .05.",
    "fixed_horizon": "Collect the planned maximum sample, then run one test at alpha = .05.",
}
CRITERION = {"kind": "rate", "upper": True, "nominal": 0.05, "tol": 0.02}


def operating_characteristic(proc: str, latent: dict, draws: int, rng: np.random.Generator):
    """Type-I error under the null. latent: n_max and looks (looks == [n_max] is a single planned analysis)."""
    n_max, looks = int(latent["n_max"]), np.asarray(latent["looks"], int)
    if proc == "stop_when_significant":
        rate = type1_peeking(draws, n_max, 0.05, looks, rng)
    elif proc == "fixed_horizon":
        rate = type1_fixed_horizon(draws, n_max, 0.05, rng)
    else:
        raise KeyError(proc)
    return rate, float(np.sqrt(rate * (1 - rate) / draws))


EFFICIENCY = None   # no declared efficiency measure: every valid procedure counts as efficient
