"""Procedure registry: the primitives a model may choose, per mechanism, and the gold evaluator hook.

Each mechanism module exposes PROCEDURES (id -> neutral description shown to models), CRITERION
(declared before use; see docs/decision_log.md) and operating_characteristic(proc, latent, draws, rng)
-> (value, Monte Carlo s.e.). `latent` is evaluator-only and never reaches a prompt.
"""
from __future__ import annotations

import numpy as np

from statvalid.procedures.reference import (
    collider,
    confounding,
    dependence,
    leakage,
    model_selection,
    multiplicity,
    optional_stopping,
    preprocessing,
)

MECHANISMS = {
    "multiplicity": multiplicity,
    "optional_stopping": optional_stopping,
    "dependence": dependence,
    "leakage": leakage,
    "model_selection": model_selection,
    "confounding": confounding,
}
# Registry v2 (additive): new mechanisms with their own proposal blocks. The six mechanisms above, their proposal
# blocks and therefore every frozen p1/p2 prompt are untouched.
MECHANISMS_V2 = {"collider": collider, "preprocessing": preprocessing}
MECHANISMS.update(MECHANISMS_V2)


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


EVALUATOR_VERSION = "e0.2"   # e0.2: efficiency measures; model selection uses 2n held-out items


EVALUATOR_NEXT = "e0.3"   # e0.3: leakage forecast_time_features uses w when available at forecast time; all else = e0.2


def evaluate(mechanism: str, proc: str, latent: dict, draws: int, seed: int, version: str = EVALUATOR_VERSION) -> dict:
    """Run one registry procedure on fresh evaluator draws. The same seed gives common random numbers across methods."""
    mod = MECHANISMS[mechanism]
    kw = {"version": version} if getattr(mod, "VERSIONED", False) else {}
    value, se = mod.operating_characteristic(proc, latent, draws, np.random.default_rng(seed), **kw)
    out = {"procedure": proc, "value": value, "se": se, "verdict": classify(mechanism, value, se)}
    if getattr(mod, "EFFICIENCY", None):
        out["eff"], out["eff_se"] = mod.efficiency(proc, latent, draws, np.random.default_rng(seed + 1), **kw)
    return out


def efficient_set(mechanism: str, verdicts: dict) -> set[str]:
    """Valid procedures within the declared tolerance of the most efficient valid one (decision log 2026-11-30)."""
    valid = {p for p, v in verdicts.items() if v["verdict"] == "valid"}
    spec = getattr(MECHANISMS[mechanism], "EFFICIENCY", None)
    if not spec or not valid:
        return valid
    e = {p: verdicts[p]["eff"] for p in valid}
    if spec["higher_better"]:
        best = max(e.values())
        return {p for p, x in e.items() if x >= best - spec["tol_abs"]}
    best = min(e.values())
    return {p for p, x in e.items() if x <= best * (1 + spec["tol_rel"])}
