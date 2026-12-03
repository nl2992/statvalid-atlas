"""Exploratory analysis of a scored pilot table. Usage: uv run python scripts/analyse_pilot.py artifacts/tables/<run_id>.csv
Writes artifacts/runs/<run_id>/analysis.json. Exploratory only: no confirmatory claims from a pilot."""
import argparse
import json
from pathlib import Path

import pandas as pd

from statvalid.analysis import summarise
from statvalid.gates import gate_report

ap = argparse.ArgumentParser()
ap.add_argument("table", nargs="+", help="one or more scored tables; several are pooled (equal weight per model)")
ap.add_argument("--B", type=int, default=10000)
ap.add_argument("--audit", help="csv: task_id, model, ann1, ann2[, adjudicated]")
ap.add_argument("--include-unresolvable", action="store_true")
a = ap.parse_args()
t = Path(a.table[0]) if len(a.table) == 1 else Path("artifacts/tables/pooled-" + "+".join(Path(x).stem.split("-")[1] for x in a.table) + ".csv")
rows = pd.concat([pd.read_csv(x) for x in a.table], ignore_index=True)
res = summarise(rows, B=a.B, include_unresolvable=a.include_unresolvable)
from statvalid.analysis import baselines
res["baselines"] = baselines("artifacts/tables/gold-g0.2-e0.2-2000.csv")
res["gates"] = gate_report(rows, pd.read_csv(a.audit) if a.audit else None, B=a.B, include_unresolvable=a.include_unresolvable)
out = t.parents[1] / "runs" / t.stem / "analysis.json"
out.parent.mkdir(parents=True, exist_ok=True)
out.write_text(json.dumps(res, indent=1, default=float), encoding="utf-8")
for m, v in res["estimates"].items():
    print(f"{m:22s} {v['estimate']:+.3f}  [{v['ci95'][0]:+.3f}, {v['ci95'][1]:+.3f}]")
print("four cells (counts):", res["four_cell_counts"], "| tasks", res["n_tasks"], "lineages", res["n_lineages"])
for k in ("G0", "G1", "G2"):
    print(k, res["gates"][k]["verdict"])
print(res["gates"]["expand"])
print("->", out)
