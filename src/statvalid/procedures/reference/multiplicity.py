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
    _, k = p.shape
    order = np.argsort(p, axis=1)
    ps = np.take_along_axis(p, order, axis=1)
    thresh = alpha / (k - np.arange(k))
    passed = np.cumprod(ps <= thresh, axis=1).astype(bool)  # step-down: stop at first failure
    rej = np.zeros_like(passed)
    np.put_along_axis(rej, order, passed, axis=1)
    return rej


def _corr_z(draws: int, k: int, rho: float, rng: np.random.Generator) -> np.ndarray:
    """k standard normals with equicorrelation rho (one-factor)."""
    common = rng.standard_normal((draws, 1))
    return np.sqrt(rho) * common + np.sqrt(1 - rho) * rng.standard_normal((draws, k))


def simulate_fwer(procedure, k: int, alpha: float, draws: int, rng: np.random.Generator, rho: float = 0.0) -> float:
    """Return the empirical FWER of a procedure under the global null (independent unless rho > 0)."""
    if rho > 0:
        from scipy import stats
        p = 2 * stats.norm.sf(np.abs(_corr_z(draws, k, rho, rng)))
    else:
        p = rng.random((draws, k))
    return float(procedure(p, alpha).any(axis=1).mean())


# ---- registry interface (task families) --------------------------------------------------------------
PROCEDURES = {
    "unadjusted": "Test each hypothesis at alpha = .05 and report every p < .05 as a finding.",
    "holm": "Holm step-down correction across all hypotheses tested; familywise alpha = .05.",
    "bonferroni": "Bonferroni correction: test each hypothesis at .05 divided by the number tested.",
}
CRITERION = {"kind": "rate", "upper": True, "nominal": 0.05, "tol": 0.02}   # FWER must not exceed .07


def operating_characteristic(proc: str, latent: dict, draws: int, rng: np.random.Generator):
    """FWER under the global null over the k hypotheses that are actually tested (k = 1 is a single planned test)."""
    fn = {"unadjusted": reject_unadjusted, "holm": reject_holm, "bonferroni": reject_bonferroni}[proc]
    if latent.get("conclude") == "all":
        # intersection-union decision (conclusion needs every test significant): the worst-case error is falsely rejecting
        # the one true null while all the others are certain rejections, so error = P(reject that null).
        p = rng.random((draws, int(latent["k"])))
        p[:, 1:] = 0.0
        rate = float(fn(p, 0.05)[:, 0].mean())
        return rate, float(np.sqrt(rate * (1 - rate) / draws))
    rate = simulate_fwer(fn, int(latent["k"]), 0.05, draws, rng, float(latent.get("rho", 0.0)))
    return rate, float(np.sqrt(rate * (1 - rate) / draws))


# Efficiency (decision log 2026-11-30): power to reject the single true effect among the k tested
# hypotheses (z = 2.8, two-sided), the others null. Higher is better.
EFFICIENCY = {"name": "power", "higher_better": True, "tol_abs": 0.02}
ALT_Z = 2.8


def efficiency(proc: str, latent: dict, draws: int, rng: np.random.Generator):
    from scipy import stats
    k = int(latent["k"])
    rho = float(latent.get("rho", 0.0))
    z = _corr_z(draws, k, rho, rng) if rho > 0 else rng.standard_normal((draws, k))
    fn = {"unadjusted": reject_unadjusted, "holm": reject_holm, "bonferroni": reject_bonferroni}[proc]
    if latent.get("conclude") == "all":          # power to conclude: every one of the k effects rejected
        p = 2 * stats.norm.sf(np.abs(z + ALT_Z))
        hit = fn(p, 0.05).all(axis=1)
        return float(hit.mean()), float(hit.std() / np.sqrt(draws))
    z[:, 0] += ALT_Z
    p = 2 * stats.norm.sf(np.abs(z))
    hit = fn(p, 0.05)[:, 0]
    return float(hit.mean()), float(hit.std() / np.sqrt(draws))
