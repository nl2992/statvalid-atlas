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
    "best_on_test": "Evaluate every candidate on the test set; report the best model and its test accuracy.",
    "select_on_validation": "Choose the model on a separate validation set; report its accuracy on an untouched test set.",
}
CRITERION = {"kind": "mean", "upper": True, "threshold": 0.01}   # mean optimism must not exceed 1 accuracy point


def operating_characteristic(proc: str, latent: dict, draws: int, rng: np.random.Generator):
    a = np.asarray(latent["true_accuracies"], float)
    n = int(latent["n_eval"])
    test = rng.binomial(n, a, size=(draws, len(a))) / n
    if proc == "best_on_test":
        sel = test.argmax(1)
        reported = test[np.arange(draws), sel]
    elif proc == "select_on_validation":
        val = rng.binomial(n, a, size=(draws, len(a))) / n
        sel = val.argmax(1)
        reported = test[np.arange(draws), sel]
    else:
        raise KeyError(proc)
    opt = reported - a[sel]
    return float(opt.mean()), float(opt.std(ddof=1) / np.sqrt(draws))
