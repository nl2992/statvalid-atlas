"""Procedure registry: the primitives a model may choose, per mechanism, and the gold evaluator hook.

Each mechanism module exposes PROCEDURES (id -> neutral description shown to models), CRITERION
(declared before use; see docs/decision_log.md) and operating_characteristic(proc, latent, draws, rng)
-> (value, Monte Carlo s.e.). `latent` is evaluator-only and never reaches a prompt.
"""
from __future__ import annotations

import numpy as np

from statvalid.procedures.reference import (
    confounding,
    dependence,
    leakage,
    model_selection,
    multiplicity,
    optional_stopping,
)

MECHANISMS = {
    "multiplicity": multiplicity,
    "optional_stopping": optional_stopping,
    "dependence": dependence,
    "leakage": leakage,
    "model_selection": model_selection,
    "confounding": confounding,
}


def procedures(mechanism: str) -> dict[str, str]:
    return dict(MECHANISMS[mechanism].PROCEDURES)


def classify(mechanism: str, value: float, se: float, z: float = 2.0) -> str:
    """'valid', 'invalid' or 'ambiguous' against the mechanism's declared criterion (ambiguous: within z s.e.)."""
    c = MECHANISMS[mechanism].CRITERION
    if c["kind"] == "rate":
        thr = c["nominal"] + c["tol"] if c["upper"] else c["nominal"] - c["tol"]
    else:
        thr = c["threshold"]
    if abs(value - thr) <= z * max(se, 1e-12):
        return "ambiguous"
    ok = value < thr if c["upper"] else value > thr
    return "valid" if ok else "invalid"


def evaluate(mechanism: str, proc: str, latent: dict, draws: int, seed: int) -> dict:
    """Run one registry procedure on fresh evaluator draws. The same seed gives common random numbers across methods."""
    value, se = MECHANISMS[mechanism].operating_characteristic(proc, latent, draws, np.random.default_rng(seed))
    return {"procedure": proc, "value": value, "se": se, "verdict": classify(mechanism, value, se)}
