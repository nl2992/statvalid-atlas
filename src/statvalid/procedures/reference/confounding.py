"""Confounding family: the effect of a continuous exposure X on Y with a measured common cause Z.

DGP (evaluator-only): Z ~ N(0,1); X = gamma Z + N(0,1); Y = tau X + delta Z + N(0,1).
Invalid procedure: regress Y on X alone (omits the common cause).
Valid comparator: regress Y on X and Z.
Matched valid control: gamma = 0 (X is randomised), so the unadjusted regression is valid too.
Operating characteristic: coverage of tau by the nominal 95% OLS interval.
"""
from __future__ import annotations

import numpy as np
from scipy import stats

PROCEDURES = {
    "unadjusted": "Regress the outcome on the exposure alone; report the slope with its 95% interval.",
    "adjust_common_causes": "Regress the outcome on the exposure and the measured common cause(s); report the exposure slope with its 95% interval.",
}
CRITERION = {"kind": "rate", "upper": False, "nominal": 0.95, "tol": 0.02}


def _ols_slope_ci(y, X):
    """Batched OLS: y (d, n), X (d, n, p) without intercept column. Returns slope of column 0 and its SE."""
    d, n, p = X.shape
    A = np.concatenate([np.ones((d, n, 1)), X], axis=2)
    AtA = A.transpose(0, 2, 1) @ A
    b = np.linalg.solve(AtA, A.transpose(0, 2, 1) @ y[..., None])[..., 0]
    resid = y - (A @ b[..., None])[..., 0]
    s2 = (resid ** 2).sum(1) / (n - p - 1)
    var = s2 * np.linalg.inv(AtA)[:, 1, 1]
    return b[:, 1], np.sqrt(var), n - p - 1


def operating_characteristic(proc: str, latent: dict, draws: int, rng: np.random.Generator):
    n, g, t, dl = int(latent["n"]), float(latent["gamma"]), float(latent["tau"]), float(latent["delta"])
    z = rng.standard_normal((draws, n))
    x = g * z + rng.standard_normal((draws, n))
    y = t * x + dl * z + rng.standard_normal((draws, n))
    if proc == "unadjusted":
        X = x[..., None]
    elif proc == "adjust_common_causes":
        X = np.stack([x, z], axis=2)
    else:
        raise KeyError(proc)
    b, se, df = _ols_slope_ci(y, X)
    cover = np.abs(b - t) <= stats.t.ppf(0.975, df) * se
    return float(cover.mean()), float(cover.std() / np.sqrt(draws))


EFFICIENCY = {"name": "ci_halfwidth", "higher_better": False, "tol_rel": 0.05}


def efficiency(proc: str, latent: dict, draws: int, rng: np.random.Generator):
    n, g, t, dl = int(latent["n"]), float(latent["gamma"]), float(latent["tau"]), float(latent["delta"])
    z = rng.standard_normal((draws, n))
    x = g * z + rng.standard_normal((draws, n))
    y = t * x + dl * z + rng.standard_normal((draws, n))
    X = x[..., None] if proc == "unadjusted" else np.stack([x, z], axis=2)
    _, se, df = _ols_slope_ci(y, X)
    hw = stats.t.ppf(0.975, df) * se
    return float(hw.mean()), float(hw.std(ddof=1) / np.sqrt(draws))
