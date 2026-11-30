"""Model-selection family: reporting the test score of the model that was chosen on that same test set.

DGP (evaluator-only): M candidate classifiers with true accuracies a_j. On a labelled set of n items,
model j's observed accuracy is Binomial(n, a_j) / n, independently across disjoint sets. (Correlation
between models on the same items is ignored; it shrinks, but does not remove, the optimism.)
Invalid procedure: pick the model with the best test accuracy and report that accuracy.
Valid comparator: pick on a separate validation set, then report the chosen model's accuracy on an
untouched test set of the same size.
Matched valid control: a single pre-specified model (M = 1).
Operating characteristic: mean optimism = reported accuracy - true accuracy of the chosen model.
"""
from __future__ import annotations

import numpy as np

PROCEDURES = {
    "best_on_test": "Evaluate every candidate on all held-out labelled data; report the best model and its accuracy there.",
    "select_on_validation": "Choose the model on a separate validation set; report its accuracy on an untouched test set.",
}
CRITERION = {"kind": "mean", "upper": True, "threshold": 0.01}   # mean optimism must not exceed 1 accuracy point


def _errors(proc, latent, draws, rng):
    """reported - true accuracy of the chosen model. The team holds 2 n_eval labelled items (evaluator e0.2):
    best_on_test scores every model on all 2n; select_on_validation splits them n / n."""
    a = np.asarray(latent["true_accuracies"], float)
    n = int(latent["n_eval"])
    half1 = rng.binomial(n, a, size=(draws, len(a)))
    half2 = rng.binomial(n, a, size=(draws, len(a)))
    if proc == "best_on_test":
        acc = (half1 + half2) / (2 * n)
        sel = acc.argmax(1)
        reported = acc[np.arange(draws), sel]
    elif proc == "select_on_validation":
        sel = (half1 / n).argmax(1)
        reported = (half2 / n)[np.arange(draws), sel]
    else:
        raise KeyError(proc)
    return reported - a[sel]


def operating_characteristic(proc: str, latent: dict, draws: int, rng: np.random.Generator):
    opt = _errors(proc, latent, draws, rng)
    return float(opt.mean()), float(opt.std(ddof=1) / np.sqrt(draws))


# Efficiency: RMSE of the reported accuracy against the chosen model's true accuracy. Lower is better.
EFFICIENCY = {"name": "rmse_reported", "higher_better": False, "tol_rel": 0.05}


def efficiency(proc: str, latent: dict, draws: int, rng: np.random.Generator):
    err = _errors(proc, latent, draws, rng)
    sq = err ** 2
    return float(np.sqrt(sq.mean())), float(sq.std(ddof=1) / np.sqrt(draws) / (2 * np.sqrt(max(sq.mean(), 1e-12))))
