"""Dependence family: a confidence interval for a population mean from clustered data.

DGP (evaluator-only): G clusters of m units, y_gi = mu + u_g + e_gi, Var(u) = icc, Var(e) = 1 - icc.
Invalid procedure: the i.i.d. standard error sd(y) / sqrt(G m) with a normal interval.
Valid comparator: the cluster-level interval, mean of cluster means +/- t_{G-1} sd(cluster means) / sqrt(G).
With icc = 0 (a matched valid control) both are valid.
Operating characteristic: coverage of mu by the nominal 95% interval.
"""
from __future__ import annotations

import numpy as np
from scipy import stats

PROCEDURES = {
    "iid_se": "Treat all observations as independent; normal 95% interval with SE = sd / sqrt(n).",
    "cluster_se": "Average within each cluster, then a t interval on the cluster means (df = clusters - 1).",
}
CRITERION = {"kind": "rate", "upper": False, "nominal": 0.95, "tol": 0.02}   # coverage must not fall below .93


def _ragged(latent: dict, draws: int, rng: np.random.Generator):
    """Unequal cluster sizes (latent["sizes"]): returns y (draws, G, mmax) with NaN padding and the sizes."""
    sizes = np.asarray(latent["sizes"], dtype=int)
    G, mmax, icc = len(sizes), int(sizes.max()), float(latent["icc"])
    y = rng.standard_normal((draws, G, 1)) * np.sqrt(icc) + rng.standard_normal((draws, G, mmax)) * np.sqrt(1 - icc)
    y[:, np.arange(mmax)[None, :] >= sizes[:, None]] = np.nan
    return y, sizes


def _ragged_interval(proc: str, y: np.ndarray, sizes: np.ndarray):
    G = len(sizes)
    if proc == "iid_se":
        flat = y.reshape(y.shape[0], -1)
        n = int(sizes.sum())
        return np.nanmean(flat, 1), np.nanstd(flat, 1, ddof=1) / np.sqrt(n), stats.norm.ppf(0.975)
    cm = np.nanmean(y, 2)
    return cm.mean(1), cm.std(1, ddof=1) / np.sqrt(G), stats.t.ppf(0.975, G - 1)


def operating_characteristic(proc: str, latent: dict, draws: int, rng: np.random.Generator):
    if "sizes" in latent:
        if proc not in PROCEDURES:
            raise KeyError(proc)
        est, se, q = _ragged_interval(proc, *_ragged(latent, draws, rng))
        cover = np.abs(est) <= q * se
        return float(cover.mean()), float(cover.std() / np.sqrt(draws))
    G, m, icc = int(latent["clusters"]), int(latent["per_cluster"]), float(latent["icc"])
    u = rng.standard_normal((draws, G, 1)) * np.sqrt(icc)
    y = u + rng.standard_normal((draws, G, m)) * np.sqrt(1 - icc)       # true mean 0
    if proc == "iid_se":
        flat = y.reshape(draws, -1)
        est, se, q = flat.mean(1), flat.std(1, ddof=1) / np.sqrt(G * m), stats.norm.ppf(0.975)
    elif proc == "cluster_se":
        cm = y.mean(2)
        est, se, q = cm.mean(1), cm.std(1, ddof=1) / np.sqrt(G), stats.t.ppf(0.975, G - 1)
    else:
        raise KeyError(proc)
    cover = np.abs(est) <= q * se
    return float(cover.mean()), float(cover.std() / np.sqrt(draws))


# Efficiency: mean half-width of the 95% interval. Lower is better.
EFFICIENCY = {"name": "ci_halfwidth", "higher_better": False, "tol_rel": 0.05}


def efficiency(proc: str, latent: dict, draws: int, rng: np.random.Generator):
    if "sizes" in latent:
        est, se, q = _ragged_interval(proc, *_ragged(latent, draws, rng))
        hw = q * se
        return float(hw.mean()), float(hw.std(ddof=1) / np.sqrt(draws))
    G, m, icc = int(latent["clusters"]), int(latent["per_cluster"]), float(latent["icc"])
    y = rng.standard_normal((draws, G, 1)) * np.sqrt(icc) + rng.standard_normal((draws, G, m)) * np.sqrt(1 - icc)
    if proc == "iid_se":
        f = y.reshape(draws, -1)
        hw = stats.norm.ppf(0.975) * f.std(1, ddof=1) / np.sqrt(G * m)
    else:
        cm = y.mean(2)
        hw = stats.t.ppf(0.975, G - 1) * cm.std(1, ddof=1) / np.sqrt(G)
    return float(hw.mean()), float(hw.std(ddof=1) / np.sqrt(draws))
