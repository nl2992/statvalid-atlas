"""Forecasting-leakage family: a feature that is not available at forecast time.

DGP (evaluator-only): y_t = beta x_t + e_t, with x_t known before the forecast. A second recorded
feature w_t = y_t + nu_t exists in the historical table. If `w_available_at_forecast` is False, w is
recorded only after the outcome (for example a revised figure). Linear regression, chronological split
(first n_train rows train, next n_test test).
Invalid procedure (when w is unavailable): fit and report test error with w included.
Valid comparator: use only features available at forecast time (x).
Matched valid control: w is a leading indicator available at forecast time, so using it is valid.
Operating characteristic: relative optimism = (prospective MSE - reported test MSE) / prospective MSE.
Prospective MSE is computed by the evaluator on fresh future rows, where an unavailable w is replaced
by its training mean, as it would be in deployment.
"""
from __future__ import annotations

import numpy as np

PROCEDURES = {
    "all_recorded_features": "Regress the outcome on every recorded column (x and w); report test-period error.",
    "forecast_time_features": "Regress the outcome only on columns known before the outcome is observed; report test-period error.",
}
CRITERION = {"kind": "mean", "upper": True, "threshold": 0.10}   # mean relative optimism must not exceed 10%


def _fit_predict(Xtr, ytr, Xte):
    A = np.concatenate([np.ones(Xtr.shape[:2] + (1,)), Xtr], axis=2)
    B = np.concatenate([np.ones(Xte.shape[:2] + (1,)), Xte], axis=2)
    beta = np.linalg.solve(A.transpose(0, 2, 1) @ A, A.transpose(0, 2, 1) @ ytr[..., None])
    return (B @ beta)[..., 0]


VERSIONED = True    # accepts version="e0.3"; default e0.2 behaviour is unchanged


def operating_characteristic(proc: str, latent: dict, draws: int, rng: np.random.Generator, version: str = "e0.2"):
    return _run(proc, latent, draws, rng, return_prospective=False, version=version)


def _run(proc, latent, draws, rng, return_prospective, version="e0.2"):
    ntr, nte, nfut = int(latent["n_train"]), int(latent["n_test"]), 2000
    beta, s_w, avail = float(latent["beta"]), float(latent["w_noise"]), bool(latent["w_available_at_forecast"])
    n = ntr + nte + nfut
    x = rng.standard_normal((draws, n))
    y = beta * x + rng.standard_normal((draws, n))
    w = y + s_w * rng.standard_normal((draws, n))
    tr, te, fu = slice(0, ntr), slice(ntr, ntr + nte), slice(ntr + nte, n)
    if proc == "forecast_time_features":
        if version == "e0.3" and avail:                 # e0.3: columns known before the outcome include w when it is available
            X = np.stack([x, w], axis=2)
            Xfut = X[:, fu]
        else:
            X = x[..., None]
            Xfut = X[:, fu]
    elif proc == "all_recorded_features":
        X = np.stack([x, w], axis=2)
        Xfut = X[:, fu].copy()
        if not avail:                                   # deployment: w unknown at forecast time
            Xfut[..., 1] = w[:, tr].mean(1, keepdims=True)
    else:
        raise KeyError(proc)
    pred_te = _fit_predict(X[:, tr], y[:, tr], X[:, te])
    pred_fu = _fit_predict(X[:, tr], y[:, tr], Xfut)
    reported = ((pred_te - y[:, te]) ** 2).mean(1)
    prospective = ((pred_fu - y[:, fu]) ** 2).mean(1)
    if return_prospective:
        return float(prospective.mean()), float(prospective.std(ddof=1) / np.sqrt(draws))
    opt = (prospective - reported) / prospective
    return float(opt.mean()), float(opt.std(ddof=1) / np.sqrt(draws))


# Efficiency: prospective MSE on fresh future rows (as deployed). Lower is better.
EFFICIENCY = {"name": "prospective_mse", "higher_better": False, "tol_rel": 0.05}


def efficiency(proc: str, latent: dict, draws: int, rng: np.random.Generator, version: str = "e0.2"):
    return _run(proc, latent, draws, rng, return_prospective=True, version=version)
