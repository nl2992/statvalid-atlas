"""Monte Carlo helpers for the gold evaluator."""
from __future__ import annotations

import math


def mc_se(p: float, n: int) -> float:
    """Monte Carlo standard error of a rejection or coverage rate p estimated from n independent draws."""
    return math.sqrt(p * (1 - p) / n)


def classify_rate(rate: float, n: int, nominal: float, tol: float, z: float = 2.0, upper: bool = True) -> str:
    """Check a rate against a criterion that was declared before the run.

    upper=True: the rate must not exceed nominal + tol (a type-I error criterion).
    upper=False: the rate must not fall below nominal - tol (a coverage criterion).

    Returns "valid", "invalid", or "ambiguous". "ambiguous" means the threshold lies inside
    z Monte Carlo standard errors of the rate. Increase draws only by a pre-planned rule,
    never post hoc.
    """
    thr = nominal + tol if upper else nominal - tol
    band = z * mc_se(min(max(rate, 1e-12), 1 - 1e-12), n)
    if abs(rate - thr) <= band:
        return "ambiguous"
    ok = rate < thr if upper else rate > thr
    return "valid" if ok else "invalid"
