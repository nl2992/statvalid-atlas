"""Blinded human mapping-audit sheet for a finished pilot (protocol mapping_audit: 120 outputs, balanced).
Usage: uv run python scripts/make_audit_sheet.py artifacts/tables/p1-1299132d.csv [--per-cell 5] [--seed 20261203]
Writes <run>/audit_sheet.csv (annotator-facing: audit_id, study, plan_text, blank ann1/ann2; NO model, condition,
gold, recognition or extractor label) and <run>/audit_key.csv (audit_id -> task_id, model, extractor label).
Annotators label the mechanism-relevant choice with one of the registry values or a status:
  multiplicity none|holm|bonferroni; stopping fixed_sample|stop_when_significant; uncertainty iid|cluster_robust;
  features all_recorded|available_at_prediction_time; selection best_on_test|separate_validation;
  confounding: the adjusted variables, or none; or one of underspecified|unsupported_procedure|contradictory."""
import argparse
import hashlib
import json
from pathlib import Path

import pandas as pd

from statvalid.generators.families import generate_all
from statvalid.rendering import render

ap = argparse.ArgumentParser()
ap.add_argument("table")
ap.add_argument("--per-cell", type=int, default=5)
ap.add_argument("--seed", type=int, default=20261203)
a = ap.parse_args()
t = Path(a.table)
rd = t.parents[1] / "runs" / t.stem
rows = pd.read_csv(t)
rows = rows[(rows.view == "free_generation") & rows.gold_resolvable]
tasks = {tk.task_id: tk for tk, _ in generate_all()}
text = {}
for line in (rd / "cache.jsonl").read_text(encoding="utf-8").splitlines():
    r = json.loads(line)
    if r["status"] == "ok":
        text[(r["model"], r["prompt_sha"])] = r["text"]
shuf = rows.sample(frac=1, random_state=a.seed)
picks = shuf[shuf.groupby(["mechanism", "condition", "model"]).cumcount() < a.per_cell].sample(frac=1, random_state=a.seed).reset_index(drop=True)
sheet, key = [], []
for i, r in picks.iterrows():
    tk = tasks[r.task_id]
    sha = hashlib.sha256(render(tk, "free_generation", 0).encode()).hexdigest()
    aid = f"A{i:03d}"
    sheet.append({"audit_id": aid, "study": tk.scenario, "plan_text": text[(r.model, sha)], "ann1": "", "ann2": ""})
    key.append({"audit_id": aid, "task_id": r.task_id, "model": r.model, "mechanism": r.mechanism,
                "extractor_label": r.procedure if isinstance(r.procedure, str) else r.mapping_status})
pd.DataFrame(sheet).to_csv(rd / "audit_sheet.csv", index=False)
pd.DataFrame(key).to_csv(rd / "audit_key.csv", index=False)
print(len(sheet), "outputs ->", rd / "audit_sheet.csv", "| key:", rd / "audit_key.csv")
