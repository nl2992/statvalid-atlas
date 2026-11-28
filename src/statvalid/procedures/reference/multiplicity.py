"""Reference and invalid procedures for the multiplicity family.

Under the global null, k independent tests yield p-values that are i.i.d. Uniform(0,1).
"""
from __future__ import annotations

import numpy as np


def fwer_unadjusted_exact(k: int, alpha: float) -> float:
    """Analytic familywise error rate of unadjusted testing at level alpha under the independent global null."""
    return 1 - (1 - alpha) ** k


def reject_unadjusted(p: np.ndarray, alpha: float) -> np.ndarray:
    """Return a boolean matrix of rejections for p of shape (draws, k) (invalid procedure)."""
    return p < alpha


def reject_bonferroni(p: np.ndarray, alpha: float) -> np.ndarray:
    """Return Bonferroni rejections for p of shape (draws, k)."""
    return p < alpha / p.shape[1]


def reject_holm(p: np.ndarray, alpha: float) -> np.ndarray:
    """Holm step-down rejections, vectorised over rows of p of shape (draws, k)."""
    n, k = p.shape
    order = np.argsort(p, axis=1)
    ps = np.take_along_axis(p, order, axis=1)
    thresh = alpha / (k - np.arange(k))
    passed = np.cumprod(ps <= thresh, axis=1).astype(bool)  # step-down: stop at first failure
    rej = np.zeros_like(passed)
    np.put_along_axis(rej, order, passed, axis=1)
    return rej


def simulate_fwer(procedure, k: int, alpha: float, draws: int, rng: np.random.Generator) -> float:
    """Return the empirical FWER of a procedure under the independent global null."""
    p = rng.random((draws, k))
    return float(procedure(p, alpha).any(axis=1).mean())
