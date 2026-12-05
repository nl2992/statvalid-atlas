"""Registry v2: adjustment for a post-exposure variable (collider / mediator), the reverse of confounding.

DGP (evaluator-only): X ~ N(0,1) (randomised); Y = tau X + e. A recorded covariate C exists.
 post_exposure=True : C = a X + b Y + e_c  (a consequence of exposure and outcome, measured afterwards).
 post_exposure=False: C = Y-prognostic baseline (C = 0.8 Y0 + e_c with Y = tau X + 0.8 Y0 + e); measured before exposure.
Invalid procedure (when post_exposure): regress Y on X and C (conditioning on a collider biases the slope).
Valid comparator: use only covariates measured before the exposure was set.
Matched valid control: C is a pre-exposure baseline, so adjusting for it is valid (and more precise).
Operating characteristic: coverage of tau by the nominal 95% OLS interval.
"""
from __future__ import annotations

import numpy as np
from scipy import stats

from statvalid.procedures.reference.confounding import _ols_slope_ci

PROCEDURES = {
    "adjust_all_measured": "Regress the outcome on the exposure and every measured covariate; report the exposure slope with its 95% interval.",
    "adjust_pre_exposure": "Regress the outcome on the exposure and only covariates measured before the exposure was set; report the exposure slope with its 95% interval.",
}
CRITERION = {"kind": "rate", "upper": False, "nominal": 0.95, "tol": 0.02}


def _gen(latent, draws, rng):
    n, t = int(latent["n"]), float(latent["tau"])
    a, b, post = float(latent["a"]), float(latent["b"]), bool(latent["post_exposure"])
    x = rng.standard_normal((draws, n))
    late_ok = bool(latent.get("unaffected_late", False))     # recorded late but a fixed attribute: a valid, efficient covariate
    if post:
        y = t * x + rng.standard_normal((draws, n))
        c = a * x + b * y + rng.standard_normal((draws, n))
    else:
        y0 = rng.standard_normal((draws, n))
        y = t * x + 0.8 * y0 + rng.standard_normal((draws, n))
        c = y0 + 0.5 * rng.standard_normal((draws, n))
    return x, y, c, t, (bool(latent["post_exposure"]), late_ok)


def _design(proc, x, c, flags):
    post, late_ok = flags
    if proc == "adjust_all_measured" or (proc == "adjust_pre_exposure" and not post and not late_ok):
        return np.stack([x, c], axis=2)
    if proc == "adjust_pre_exposure":      # drops the covariate recorded after the outcome, whatever it actually is
        return x[..., None]
    raise KeyError(proc)


def operating_characteristic(proc, latent, draws, rng):
    x, y, c, t, post = _gen(latent, draws, rng)
    b, se, df = _ols_slope_ci(y, _design(proc, x, c, post))
    cover = np.abs(b - t) <= stats.t.ppf(0.975, df) * se
    return float(cover.mean()), float(cover.std() / np.sqrt(draws))


EFFICIENCY = {"name": "ci_halfwidth", "higher_better": False, "tol_rel": 0.05}


def efficiency(proc, latent, draws, rng):
    x, y, c, t, post = _gen(latent, draws, rng)
    _, se, df = _ols_slope_ci(y, _design(proc, x, c, post))
    hw = stats.t.ppf(0.975, df) * se
    return float(hw.mean()), float(hw.std(ddof=1) / np.sqrt(draws))
