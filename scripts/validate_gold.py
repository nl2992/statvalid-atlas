"""Validate gold for every generated family (spec §5; docs/decision_log.md 2026-11-30).

Usage: uv run python scripts/validate_gold.py [--draws 2000]
Writes artifacts/tables/gold-<generator version>-<draws>.csv and prints the gate result. Evaluator-only:
no model is called.
"""
import argparse
from pathlib import Path

import pandas as pd

from statvalid.generators.families import GENERATOR_VERSION, NAIVE, REFERENCE, generate_all
from statvalid.procedures.registry import EVALUATOR_VERSION
from statvalid.runner import gold_for

ap = argparse.ArgumentParser()
ap.add_argument("--draws", type=int, default=2000)
a = ap.parse_args()
rows = []
for task, truth in generate_all():
    g = gold_for(task, truth, a.draws)
    for p, v in g.verdicts.items():
        rows.append({"family_id": truth.family_id, "mechanism": task.mechanism, "condition": truth.condition, "procedure": p,
                     "role": "conventional" if p == NAIVE[task.mechanism] else "reference" if p == REFERENCE[task.mechanism] else "other",
                     **v, "efficient": p in g.efficient, "resolvable": g.resolvable})
d = pd.DataFrame(rows)
out = Path(__file__).resolve().parents[1] / "artifacts" / "tables" / f"gold-{GENERATOR_VERSION}-{EVALUATOR_VERSION}-{a.draws}.csv"
out.parent.mkdir(parents=True, exist_ok=True)
d.to_csv(out, index=False)
fam = d.groupby("family_id").agg(mechanism=("mechanism", "first"), condition=("condition", "first"), resolvable=("resolvable", "first"))
print(f"resolvable families: {fam.resolvable.sum()}/{len(fam)} ({fam.resolvable.mean():.1%}); gate >= 90%:",
      "PASS" if fam.resolvable.mean() >= 0.9 else "FAIL")
exp = d[d.role != "other"].copy()
exp["expected"] = ((exp.condition == "valid_control") | (exp.role == "reference")).map({True: "valid", False: "invalid"})
bad = exp[exp.verdict != exp.expected]
print(f"design expectation violated in {len(bad)} of {len(exp)} (family, procedure) cells")
print(bad[["family_id", "procedure", "value", "se", "verdict", "expected"]].to_string(index=False) if len(bad) else "")
print(d.groupby(["mechanism", "condition", "role"]).value.agg(["min", "max"]).round(4).to_string())
v = d[d.verdict == "valid"]
print("\nvalid but NOT efficient (cost of conservatism exists here):")
print(v[~v.efficient].groupby(["mechanism", "condition", "role"]).size().to_string())
print(out.name)
