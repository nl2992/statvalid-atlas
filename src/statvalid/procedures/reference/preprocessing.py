"""Registry v2: outcome-based feature screening before the train/test split.

DGP (evaluator-only): n_train + n_test rows, p candidate features, the outcome depends on the first
`n_signal` of them (weakly) and the rest are noise. The team keeps the k features most correlated with the
outcome.
Invalid procedure (screen_candidates > k): screen on all rows (train and test), then fit on train and report test
error; the test rows already influenced which features were kept.
Valid comparator: screen on the training rows only.
Matched valid control: there is nothing to screen (p == k, features chosen from prior literature), so both procedures
use the same features.
Operating characteristic: relative optimism = (prospective MSE - reported test MSE) / prospective MSE, with the
prospective MSE computed on fresh rows. Declared threshold: mean optimism <= 10%.
"""
from __future__ import annotations

import numpy as np

PROCEDURES = {
    "screen_then_split": "Keep the features most related to the outcome using all rows, then split into training and test rows; fit on the training rows and report test-row error.",
    "split_then_screen": "Split into training and test rows first; keep the features most related to the outcome using the training rows only; fit on them and report test-row error.",
}
CRITERION = {"kind": "mean", "upper": True, "threshold": 0.10}
EFFICIENCY = {"name": "prospective_mse", "higher_better": False, "tol_rel": 0.05}


def _topk(Xs, ys, k):
    Xc = Xs - Xs.mean(1, keepdims=True)
    yc = ys - ys.mean(1, keepdims=True)
    score = np.abs((Xc * yc[..., None]).sum(1)) / (np.sqrt((Xc ** 2).sum(1)) + 1e-12)
    return np.argsort(-score, axis=1)[:, :k]


def _run(proc, latent, draws, rng, prospective, chunk=100):
    """Draws are simulated in chunks to bound memory (draws x rows x p floats); results are identical in law."""
    vals = []
    for lo in range(0, draws, chunk):
        vals.append(_run_chunk(proc, latent, min(chunk, draws - lo), rng, prospective))
    v = np.concatenate(vals)
    return float(v.mean()), float(v.std(ddof=1) / np.sqrt(len(v)))


def _run_chunk(proc, latent, draws, rng, prospective):
    ntr, nte, p, k, ns = (int(latent[q]) for q in ("n_train", "n_test", "p", "k", "n_signal"))
    beta, nfut = float(latent["beta"]), 500
    n = ntr + nte + nfut
    X = rng.standard_normal((draws, n, p))
    y = beta * X[..., :ns].sum(2) + rng.standard_normal((draws, n))
    tr, te, fu = slice(0, ntr), slice(ntr, ntr + nte), slice(ntr + nte, n)
    if proc == "screen_then_split":
        idx = _topk(X[:, : ntr + nte], y[:, : ntr + nte], k)
    elif proc == "split_then_screen":
        idx = _topk(X[:, tr], y[:, tr], k)
    else:
        raise KeyError(proc)
    Xk = np.take_along_axis(X, idx[:, None, :], axis=2)
    A = np.concatenate([np.ones((draws, n, 1)), Xk], axis=2)
    Atr = A[:, tr]
    beta_hat = np.linalg.solve(Atr.transpose(0, 2, 1) @ Atr + 1e-9 * np.eye(k + 1), Atr.transpose(0, 2, 1) @ y[:, tr, None])
    pred = (A @ beta_hat)[..., 0]
    reported = ((pred[:, te] - y[:, te]) ** 2).mean(1)
    pro = ((pred[:, fu] - y[:, fu]) ** 2).mean(1)
    if prospective:
        return pro
    return (pro - reported) / pro


def operating_characteristic(proc, latent, draws, rng):
    return _run(proc, latent, draws, rng, False)


def efficiency(proc, latent, draws, rng):
    return _run(proc, latent, draws, rng, True)
