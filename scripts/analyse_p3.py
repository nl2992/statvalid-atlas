"""P3 analysis of scored tables (one or more models, pooled with equal weight per model).
Usage: python scripts/analyse_p3.py artifacts/tables/p3-<run>.csv [more.csv] [--B 10000]
Primary: delta_F (fault-only R - G, R from recognition_either). Also: macro estimates, G0-G2 (rec_view=recognition_either), own-plan
rates, control over-conservatism (free_generation valid but not efficient on valid controls), baselines. Provisional until the human audit."""
import argparse
import json
from pathlib import Path

import pandas as pd

from statvalid.analysis import summarise
from statvalid.gates import gate_report

ap = argparse.ArgumentParser()
ap.add_argument("table", nargs="+")
ap.add_argument("--B", type=int, default=10000)
ap.add_argument("--audit")
a = ap.parse_args()
rows = pd.concat([pd.read_csv(x) for x in a.table], ignore_index=True)
name = "p3-pooled-" + "+".join(Path(x).stem.split("-")[1] for x in a.table) if len(a.table) > 1 else Path(a.table[0]).stem
kw = {"rec_view": "recognition_either"}
res = summarise(rows, B=a.B, **kw)
res["gates"] = gate_report(rows, pd.read_csv(a.audit) if a.audit else None, B=a.B, endpoint="fault_only", **kw)
fg = rows[(rows.view == "free_generation") & rows.gold_resolvable & (rows.condition == "valid_control")]
res["control_efficiency"] = {
    "n": int(len(fg)), "valid_rate": float(fg.correct.mean()) if len(fg) else None,
    "valid_but_inefficient_rate": float((fg.correct & ~fg.efficient.astype(bool)).mean()) if len(fg) else None,
    "by_model": {m: float((g.correct & ~g.efficient.astype(bool)).mean()) for m, g in fg.groupby("model")}}
jp = rows[(rows.view == "judge_proposal") & rows.gold_resolvable]
res["judge_proposal_accuracy"] = {c: float(g.correct.mean()) for c, g in jp.groupby("condition")}
res["baselines_file"] = "artifacts/tables/p3-baselines.json"
out = Path("artifacts/runs") / name / "analysis.json"
out.parent.mkdir(parents=True, exist_ok=True)
out.write_text(json.dumps(res, indent=1, default=float), encoding="utf-8")
print("fault_only:", json.dumps(res["fault_only"], default=float)[:600])
for m, v in res["estimates"].items():
    print(f"{m:22s} {v['estimate']:+.3f}  [{v['ci95'][0]:+.3f}, {v['ci95'][1]:+.3f}]")
print("own_plan:", res["own_plan"])
print("control_efficiency:", {k: v for k, v in res["control_efficiency"].items() if k != "by_model"})
for k in ("G0", "G1", "G2"):
    print(k, res["gates"][k]["verdict"])
print("->", out)
print("fault_only mapping_sensitivity:", json.dumps(res["fault_only"]["mapping_sensitivity"], default=float))
print("G2 endpoint:", res["gates"]["G2"].get("endpoint"), res["gates"]["G2"]["macro"])
