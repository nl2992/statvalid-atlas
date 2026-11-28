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
