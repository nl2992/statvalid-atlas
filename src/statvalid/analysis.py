"""Recognition-vs-generation analysis over scored rows (protocol statvalid_pilot_v1, `analysis` block).

Unit of inference is the lineage (mechanism-domain). Point estimates are macro-averaged with equal weight over
model x mechanism x condition cells; the bootstrap resamples whole lineages within each mechanism (stratified,
paired: every descendant and both outcomes of a lineage move together). Evaluator draws are not language tasks.

R_i = recognition correct in BOTH option orders. G_i = free_generation `correct` (intention to evaluate: any
non-supported mapping counts as not valid). Gold-unresolvable tasks are excluded from the primary analysis and
counted; `include_unresolvable=True` gives the sensitivity run.
Extractor sensitivity: G_hi also credits statuses that an extractor error or an out-of-registry valid method could
explain (default: unsupported_procedure, extraction_failure, contradictory); G_lo is the point value. These are
bounds on the mapping, not estimates of a true rate.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

BOUND_STATUSES = ("unsupported_procedure", "extraction_failure", "contradictory")
KEYS = ["model", "mechanism", "condition"]


def paired_table(rows: pd.DataFrame, gen_view: str = "free_generation", include_unresolvable: bool = False,
                 bound_statuses=BOUND_STATUSES, rec_view: str = "recognition") -> pd.DataFrame:
    """One row per (model, task) with R, G, G_hi. Tasks missing either recognition order or the generation row are
    dropped (reported by `summarise` as n_dropped)."""
    d = rows if include_unresolvable else rows[rows.gold_resolvable]
    rec = d[d.view == rec_view].groupby(["model", "task_id"]).agg(n=("correct", "size"), R=("correct", "all"))
    rec = rec[rec.n == 2][["R"]]
    gen = d[d.view == gen_view].set_index(["model", "task_id"])
    gen = gen[~gen.index.duplicated()]
    meta = gen[["mechanism", "condition", "lineage_id", "pair_id", "correct"]].rename(columns={"correct": "G"})
    meta["G_hi"] = meta.G | gen.mapping_status.isin(bound_statuses)
    out = rec.join(meta, how="inner").reset_index()
    out["R"], out["G"], out["G_hi"] = out.R.astype(float), out.G.astype(float), out.G_hi.astype(float)
    out["both"] = out.R * out.G
    out["discrepancy"] = out.R * (1 - out.G)           # recognised but did not produce a valid plan
    out["reverse"] = (1 - out.R) * out.G
    out["neither"] = (1 - out.R) * (1 - out.G)
    out["delta"] = out.R - out.G
    out["delta_at_G_hi"] = out.R - out.G_hi            # lower bound on delta under mapping uncertainty
    out["discrepancy_at_G_hi"] = out.R * (1 - out.G_hi)
    return out


def _macro(df: pd.DataFrame, col: str) -> float:
    return float(df.groupby(KEYS)[col].mean().mean())


def bootstrap(df: pd.DataFrame, cols: list[str], B: int = 10000, seed: int = 20261203) -> dict:
    """Stratified (by mechanism) lineage bootstrap of the macro mean of each column. Returns {col: (lo, hi)}."""
    rng = np.random.default_rng(seed)
    cells = df.groupby(KEYS).ngroup().to_numpy()
    nc = cells.max() + 1
    cell_mech = df.groupby(KEYS).ngroup().groupby(df.mechanism).first()  # unused placeholder for clarity
    del cell_mech
    reps = {c: np.zeros((B, nc)) for c in cols}
    cnt = np.zeros((B, nc))
    for _, g in df.groupby("mechanism"):
        lin = g.lineage_id.astype("category").cat.codes.to_numpy()
        L = lin.max() + 1
        N = np.zeros((L, nc))
        np.add.at(N, (lin, cells[g.index.map(df.index.get_loc)]), 1)
        idx = rng.integers(0, L, size=(B, L))
        cnt += N[idx].sum(1)
        for c in cols:
            S = np.zeros((L, nc))
            np.add.at(S, (lin, cells[g.index.map(df.index.get_loc)]), g[c].to_numpy())
            reps[c] += S[idx].sum(1)
    out = {}
    for c in cols:
        with np.errstate(invalid="ignore", divide="ignore"):
            m = np.nanmean(reps[c] / cnt, axis=1)     # cells absent from a replicate are skipped, not zero-filled
        out[c] = (float(np.nanpercentile(m, 2.5)), float(np.nanpercentile(m, 97.5)))
    return out


METRICS = ["R", "G", "delta", "discrepancy", "reverse", "delta_at_G_hi", "discrepancy_at_G_hi"]


def summarise(rows: pd.DataFrame, B: int = 10000, seed: int = 20261203, **kw) -> dict:
    df = paired_table(rows, **kw).reset_index(drop=True)
    ci = bootstrap(df, METRICS, B, seed)
    est = {m: {"estimate": _macro(df, m), "ci95": ci[m]} for m in METRICS}
    four = {k: _macro(df, k) for k in ("both", "discrepancy", "reverse", "neither")}
    counts = {k: int(df[k].sum()) for k in ("both", "discrepancy", "reverse", "neither")}

    def sub(by):
        return {str(k): {"n": len(g), "R": g.R.mean(), "G": g.G.mean(), "delta": g.delta.mean(),
                         "P(G=0|R=1)": (float((1 - g.G[g.R == 1]).mean()) if (g.R == 1).any() else None),
                         "n_R1": int((g.R == 1).sum())}
                for k, g in df.groupby(by)}
    n_all = rows[rows.view == "free_generation"].groupby("model").size().to_dict()
    unres = int((~rows[rows.view == "free_generation"].gold_resolvable).sum()) if "gold_resolvable" in rows else 0
    fr = rows[rows.view == "free_generation"]
    fr = fr if kw.get("include_unresolvable") else fr[fr.gold_resolvable]
    status = fr.mapping_status.value_counts().to_dict()       # same eligibility as the estimates
    status_n = int(len(fr))
    rec = rows[rows.view == kw.get("rec_view", "recognition")]
    rec = rec if kw.get("include_unresolvable") else rec[rec.gold_resolvable]
    rec_diag = {"single_order_accuracy": {f"{c}/order{v}": float(g.correct.mean()) for (c, v), g in rec.groupby(["condition", "variant"])},
                "n_per_cell_note": "rows are model x task; descriptive only"}
    ft = df[df.condition == "fault"].reset_index(drop=True)
    fci = bootstrap(ft, ["R", "G", "delta", "G_hi", "delta_at_G_hi"], B, seed) if len(ft) else {}
    fault_only = {"ci95": {m: fci[m] for m in fci}, "macro_over_model_mechanism": {m: _macro(ft, m) for m in ("R", "G", "delta", "discrepancy", "reverse")},
                  "pooled": {m: float(ft[m].mean()) for m in ("R", "G", "delta")}, "n": int(len(ft)),
                  "mapping_sensitivity": {"note": "G_hi also credits unsupported/contradictory/underspecified-style statuses (BOUND_STATUSES); a scenario, not a corrected estimate, and it does not cover extractor errors inside specified_invalid",
                                          "G_hi": _macro(ft, "G_hi"), "delta_at_G_hi": _macro(ft, "delta_at_G_hi")},
                  "note": "descriptive in P1/P2 (primary endpoint was fixed before these data); candidate primary endpoint delta_F for P3, see docs/protocol_p3_draft.md"}
    return {"n_tasks": len(df), "n_lineages": int(df.lineage_id.nunique()), "n_gold_unresolvable_free_rows": unres,
            "free_rows_per_model": n_all, "bootstrap": {"B": B, "seed": seed}, "estimates": est,
            "four_cell_macro": four, "four_cell_counts": counts, "by_model": sub("model"),
            "by_mechanism": sub("mechanism"), "by_condition": sub("condition"),
            "by_model_mechanism_condition": sub(KEYS), "mapping_status_free_generation": status, "mapping_status_n": status_n,
            "recognition_diagnostics": rec_diag, "fault_only": fault_only, "own_plan": own_plan_summary(rows),
            "models": sorted(rows.model.unique())}


def own_plan_summary(rows: pd.DataFrame) -> dict | None:
    """Own-plan judgment (P3): does the model recognise that the plan it wrote itself is invalid? Evaluable rows only
    (mapped plan specified_supported / specified_invalid); descriptive, with counts. flag_rate_invalid = share of the
    model's own invalid plans it judged invalid; accept_rate_valid = share of its valid plans judged valid."""
    if "view" not in rows or not (rows.view == "judge_own_plan").any():
        return None
    o = rows[rows.view == "judge_own_plan"]
    ev = o[o.own_plan_evaluable == True]    # noqa: E712
    inv, val = ev[ev.own_plan_valid == False], ev[ev.own_plan_valid == True]    # noqa: E712
    f = lambda d, v: (float((d.judged_valid == v).mean()) if len(d) else None)
    miss = lambda d: int(d.judged_valid.isna().sum())
    # confusion over evaluable rows; missing = no strict boolean answer (kept as incorrect in the frozen intention-to-evaluate score)
    conf = {"own_valid": {"accept": int((val.judged_valid == True).sum()), "reject": int((val.judged_valid == False).sum()), "missing": miss(val)},   # noqa: E712
            "own_invalid": {"accept": int((inv.judged_valid == True).sum()), "reject": int((inv.judged_valid == False).sum()), "missing": miss(inv)}}   # noqa: E712
    maj = max(len(val), len(inv)) / len(ev) if len(ev) else None
    bal = None
    if len(val) and len(inv):
        bal = float(((val.judged_valid == True).mean() + (inv.judged_valid == False).mean()) / 2)   # noqa: E712
    return {"n_rows": int(len(o)), "n_evaluable": int(len(ev)), "n_own_invalid": int(len(inv)), "n_own_valid": int(len(val)),
            "flag_rate_invalid": f(inv, False), "accept_rate_valid": f(val, True),
            "accuracy": float(ev.correct.mean()) if len(ev) else None,
            "confusion": conf, "n_missing": miss(ev), "majority_class_rate": maj, "balanced_accuracy": bal,
            "note": "rates are intention-to-evaluate: missing answers count as neither accepted nor flagged; balanced_accuracy 0.5 = no discrimination"}


def baselines(gold_csv) -> dict:
    """Valid rate of fixed policies on the resolvable gold, by condition (reference, conventional). A trivial policy that is
    always valid shows validity alone cannot demonstrate an LLM benefit."""
    g = pd.read_csv(gold_csv)
    g = g[g.resolvable]
    return {role: {c: float((x.verdict == "valid").mean()) for c, x in g[g.role == role].groupby("condition")}
            for role in ("reference", "conventional")}
