"""Proposed decision gates G0-G2 (statvalid_pilot_v1 `proposed_gates`). Engineering thresholds, not venue criteria.

Verdicts: PASS / FAIL / NOT_EVALUABLE (an input is missing). G2 is point-estimate screening for a pilot, never
confirmatory evidence. G3/G4 (clustered intervals, cue controls, repair method) need the main study and are not
evaluated here. Analytic/reference checks for G0 come from scripts/validate_gold.py and are only flagged here.
"""
from __future__ import annotations

import pandas as pd

from statvalid.analysis import paired_table, summarise

GATES = {"resolvable_per_mechanism": 0.90, "procedure_agreement": 0.95, "max_gap_sensitivity": 0.05,
         "delta": 0.15, "min_recognition": 0.70, "max_generation": 0.85, "mechanisms": 3, "models": 2}


def g0(rows: pd.DataFrame, g=GATES) -> dict:
    t = rows[rows.view == "free_generation"].drop_duplicates("task_id")
    per = t.groupby("mechanism").gold_resolvable.mean().to_dict()
    ok = bool(per) and all(v >= g["resolvable_per_mechanism"] for v in per.values())
    return {"verdict": "PASS" if ok else "FAIL", "resolvable_per_mechanism": per,
            "note": "pooled rate is not enough; analytic/reference checks must be confirmed via scripts/validate_gold.py"}


def _label(r):
    return r.procedure if isinstance(r.procedure, str) else r.mapping_status


def g1(rows: pd.DataFrame, summary: dict, audit: pd.DataFrame | None, g=GATES) -> dict:
    """audit columns: task_id, model, ann1, ann2 (procedure id or mapping status), optional adjudicated."""
    ests = summary["estimates"]
    sens = ests["delta"]["estimate"] - ests["delta_at_G_hi"]["estimate"]
    out = {"gap_sensitivity_pp": 100 * sens, "gap_sensitivity_ok": sens <= g["max_gap_sensitivity"]}
    if audit is None:
        return {**out, "verdict": "NOT_EVALUABLE", "note": "no human mapping audit supplied"}
    a = audit.dropna(subset=["ann1", "ann2"])
    agree = float((a.ann1 == a.ann2).mean()) if len(a) else float("nan")
    out.update(n_audited=len(a), annotator_agreement=agree)
    if "adjudicated" in audit:
        f = rows[rows.view == "free_generation"].copy()
        f["ext_label"] = f.apply(_label, axis=1)
        m = audit.dropna(subset=["adjudicated"]).merge(f[["task_id", "model", "ext_label"]], on=["task_id", "model"])
        out["extractor_vs_adjudicated"] = float((m.adjudicated == m.ext_label).mean()) if len(m) else None
    ext = out.get("extractor_vs_adjudicated")
    if agree < g["procedure_agreement"]:
        return {**out, "verdict": "FAIL"}
    if ext is None:      # annotators agreeing with each other does not show the extractor is right
        return {**out, "verdict": "NOT_EVALUABLE", "note": "no adjudicated labels to compare the extractor against"}
    ok = agree >= g["procedure_agreement"] and ext >= g["procedure_agreement"] and out["gap_sensitivity_ok"]
    return {**out, "verdict": "PASS" if ok else "FAIL"}


def g2(rows: pd.DataFrame, summary: dict, g=GATES, endpoint: str = "all", **kw) -> dict:
    """endpoint="all": legacy macro over faults and controls (P1/P2). endpoint="fault_only": the P3 primary delta_F macro."""
    e = summary["estimates"]
    macro = {"delta": e["delta"]["estimate"], "R": e["R"]["estimate"], "G": e["G"]["estimate"]}
    if endpoint == "fault_only":
        fo = summary["fault_only"]["macro_over_model_mechanism"]
        macro = {"delta": fo["delta"], "R": fo["R"], "G": fo["G"]}
    macro_ok = macro["delta"] >= g["delta"] and macro["R"] >= g["min_recognition"] and macro["G"] <= g["max_generation"]
    f = paired_table(rows, **kw)
    f = f[f.condition == "fault"]
    cell = f.groupby(["model", "mechanism"])[["R", "G", "delta"]].mean()
    hit = cell[(cell.delta >= g["delta"]) & (cell.R >= g["min_recognition"]) & (cell.G <= g["max_generation"])]
    mechs, models = hit.index.get_level_values("mechanism").nunique(), hit.index.get_level_values("model").nunique()
    ok = macro_ok and mechs >= g["mechanisms"] and models >= g["models"]
    return {"verdict": "PASS" if ok else "FAIL", "macro": macro, "macro_ok": macro_ok,
            "fault_cells_meeting_pattern": [list(i) for i in hit.index], "mechanisms_with_pattern": mechs,
            "models_with_pattern": models,
            "endpoint": endpoint,
            "note": ("macro over faults only (P3 primary delta_F); " if endpoint == "fault_only" else "macro includes controls (where the right recognition answer is 'both'); ") + "the cell pattern uses faults only"}


def gate_report(rows: pd.DataFrame, audit: pd.DataFrame | None = None, B: int = 10000, endpoint: str = "all", **kw) -> dict:
    s = summarise(rows, B=B, **kw)
    r = {"G0": g0(rows), "G1": g1(rows, s, audit), "G2": g2(rows, s, endpoint=endpoint, **kw)}
    gated = r["G0"]["verdict"] == "PASS" and r["G1"]["verdict"] == "PASS"
    r["expand"] = ("candidate: new lineages and cue/own-plan controls" if gated and r["G2"]["verdict"] == "PASS"
                   else "do not expand: " + ", ".join(k for k in ("G0", "G1", "G2") if r[k]["verdict"] != "PASS"))
    r["status"] = "exploratory pilot screening only; G3/G4 need the sealed main study"
    return r
