"""Score the P3 mapping audit: annotator agreement, extractor vs adjudicated labels, and a stratum-reweighted corrected G.
Usage: python scripts/score_audit_p3.py --sheet artifacts/audit/audit_p3.csv --key artifacts/audit/audit_p3_KEY.csv
           --tables artifacts/tables/p3-*.csv [--ann1 f.csv] [--ann2 f.csv] [--adjudicated f.csv] [--out DIR] [--selftest]
Annotator files are copies of the sheet with ann1 / ann2 filled independently; the adjudicated file has audit_id,adjudicated
(adjudicator resolves only ann1 != ann2; where annotators agree and no adjudicated label is given, the agreed label is used).
Outputs: audit_scored.json and audit_for_gates.csv (task_id, model, ann1, ann2, adjudicated) for analyse_p3.py --audit.
Validity of an adjudicated procedure comes from the scored tables (same task, same procedure seen with correct True/False);
an adjudicated procedure never seen for that task is 'unscored' and excluded, not guessed. The corrected G is a pooled,
stratified estimate (stratum = extractor mapping_status) and carries a bootstrap CI over audited plans."""
import argparse
import json
from pathlib import Path

import numpy as np
import pandas as pd

NONPROC = {"underspecified", "unsupported_procedure", "contradictory"}


def wilson(k, n, z=1.96):
    if n == 0:
        return [None, None]
    p = k / n
    d = 1 + z * z / n
    c = (p + z * z / (2 * n)) / d
    h = z * np.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return [float(c - h), float(c + h)]


def kappa(x, y):
    x, y = pd.Series(x).astype(str), pd.Series(y).astype(str)
    po = float((x.values == y.values).mean())
    pe = float(sum((x == l).mean() * (y == l).mean() for l in set(x) | set(y)))
    return None if pe >= 1 else (po - pe) / (1 - pe)


def validity_map(tables):
    f = pd.concat([pd.read_csv(t) for t in tables], ignore_index=True)
    f = f[(f.view == "free_generation") & f.gold_resolvable & f.procedure.notna()]
    return {(r.task_id, r.procedure): bool(r.correct) for r in f.itertuples()}, f


def main(a):
    sheet, key = pd.read_csv(a.sheet), pd.read_csv(a.key)
    ann = sheet[["audit_id"]].copy()
    for col, path in (("ann1", a.ann1), ("ann2", a.ann2)):
        ann[col] = pd.read_csv(path).set_index("audit_id")[col].reindex(ann.audit_id).values if path else sheet[col].values
    if a.adjudicated:
        adj = pd.read_csv(a.adjudicated).set_index("audit_id")["adjudicated"]
        ann["adjudicated"] = adj.reindex(ann.audit_id).values
    else:
        ann["adjudicated"] = np.nan
    d = key.merge(ann, on="audit_id")
    both = d.ann1.notna() & d.ann2.notna()
    agree = d.ann1 == d.ann2
    d["adjudicated"] = d.adjudicated.where(d.adjudicated.notna(), d.ann1.where(agree))
    out = {"n_sheet": len(d), "n_double_annotated": int(both.sum())}
    if both.sum():
        dd = d[both]
        out["annotator_agreement"] = float((dd.ann1 == dd.ann2).mean())
        out["cohen_kappa"] = kappa(dd.ann1, dd.ann2)
        out["agreement_by_mechanism"] = {m: float((g.ann1 == g.ann2).mean()) for m, g in dd.groupby("mechanism")}
        out["n_needing_adjudication"] = int(((dd.ann1 != dd.ann2) & dd.adjudicated.isna()).sum())
    j = d[d.adjudicated.notna()].copy()
    out["n_adjudicated"] = len(j)
    if len(j):
        j["match"] = j.adjudicated == j.extractor_label
        out["extractor_vs_adjudicated"] = {"acc": float(j.match.mean()), "ci95": wilson(int(j.match.sum()), len(j))}
        out["by_status"] = {s: {"n": len(g), "acc": float(g.match.mean()), "ci95": wilson(int(g.match.sum()), len(g)),
                                "stratum_size": int(g.stratum_size.iloc[0])} for s, g in j.groupby("mapping_status")}
        out["confusion"] = pd.crosstab(j.extractor_label, j.adjudicated).to_dict()
        vm, pop = validity_map(a.tables)
        j["adj_valid"] = [None if r.adjudicated in NONPROC else vm.get((r.task_id, r.adjudicated)) for r in j.itertuples()]
        j["ext_valid"] = j.mapping_status == "specified_supported"
        # reference: the extractor's own supported rate vs the adjudicated rate in each stratum (non-procedure adjudications count as not valid)
        j["adj_ok"] = j.adj_valid.map(lambda v: v is True)
        j["scored"] = j.adjudicated.isin(NONPROC) | j.adj_valid.notna()
        out["n_unscored_adjudicated_procedure"] = int((~j.scored).sum())
        s = j[j.scored]
        fault = pop[pop.condition == "fault"]
        w = fault.mapping_status.value_counts()
        rng = np.random.default_rng(20261207)

        strata = {k: g.adj_ok.to_numpy(float) for k, g in s.groupby("mapping_status")}

        def corrected(rates):
            return float(sum(w.get(k, 0) * rates.get(k, 0.0) for k in w.index) / w.sum())

        est = corrected({k: v.mean() for k, v in strata.items()})
        reps = [corrected({k: rng.choice(v, len(v)).mean() for k, v in strata.items()}) for _ in range(a.B)]
        out["corrected_G_fault_pooled"] = {"estimate": est, "ci95": [float(np.percentile(reps, 2.5)), float(np.percentile(reps, 97.5))],
                                         "extractor_G_fault_pooled": float((fault.mapping_status == "specified_supported").mean()),
                                         "note": "pooled over models, strata by extractor status, all audited conditions pooled within stratum; a check on the extractor, not a replacement for per-model G"}
    Path(a.out).mkdir(parents=True, exist_ok=True)
    d[["task_id", "model", "ann1", "ann2", "adjudicated"]].to_csv(Path(a.out) / "audit_for_gates.csv", index=False)
    (Path(a.out) / "audit_scored.json").write_text(json.dumps(out, indent=1, default=float), encoding="utf-8")
    print(json.dumps(out, indent=1, default=float)[:3000])


def selftest(a):
    """Synthetic annotators: copy extractor labels with 10% / 12% independent flips; adjudicator = extractor label."""
    key = pd.read_csv(a.key)
    sheet = pd.read_csv(a.sheet)
    rng = np.random.default_rng(1)
    pool = sorted(set(key.extractor_label))
    tmp = Path(a.out)
    tmp.mkdir(parents=True, exist_ok=True)
    paths = {}
    for col, pf in (("ann1", .10), ("ann2", .12)):
        s = sheet.copy()
        s[col] = [l if rng.random() > pf else rng.choice(pool) for l in key.extractor_label]
        paths[col] = tmp / f"{col}.csv"
        s[["audit_id", col]].to_csv(paths[col], index=False)
    pd.DataFrame({"audit_id": key.audit_id, "adjudicated": key.extractor_label}).to_csv(tmp / "adj.csv", index=False)
    a.ann1, a.ann2, a.adjudicated = str(paths["ann1"]), str(paths["ann2"]), str(tmp / "adj.csv")
    main(a)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--sheet", default="artifacts/audit/audit_p3.csv")
    ap.add_argument("--key", default="artifacts/audit/audit_p3_KEY.csv")
    ap.add_argument("--tables", nargs="+", required=True)
    ap.add_argument("--ann1"), ap.add_argument("--ann2"), ap.add_argument("--adjudicated")
    ap.add_argument("--out", default="artifacts/audit/scored")
    ap.add_argument("--B", type=int, default=2000)
    ap.add_argument("--selftest", action="store_true")
    a = ap.parse_args()
    selftest(a) if a.selftest else main(a)
