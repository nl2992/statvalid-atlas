"""Blinded human mapping-audit sheet (v2: stratified by mapping status, several runs).
Usage: uv run python scripts/make_audit_sheet.py TABLE.csv [TABLE.csv ...] [--per-cell 8] [--seed 20261203] [--out artifacts/audit/audit_sheet_v2.csv]
Samples --per-cell eligible free-generation outputs for every model x mapping_status cell (supported, invalid,
underspecified, unsupported, contradictory, extraction_failure), so extractor errors on rows the sensitivity bound does
not credit (supported/invalid/underspecified) are measured too. Annotator sheet shows only study + plan text; the key
(audit_id -> run, task, model, extractor label) is written next to it with a _KEY suffix and must not be given to annotators.
Annotators label the mechanism-relevant choice with a registry value or a status:
  multiplicity none|holm|bonferroni; stopping fixed_sample|stop_when_significant; uncertainty iid|cluster_robust;
  features all_recorded|available_at_prediction_time; selection best_on_test|separate_validation;
  confounding: the adjusted variables or none; or underspecified|unsupported_procedure|contradictory."""
import argparse
import hashlib
import json
from pathlib import Path

import pandas as pd

from statvalid.generators.families import generate_all
from statvalid.rendering import render

ap = argparse.ArgumentParser()
ap.add_argument("tables", nargs="+")
ap.add_argument("--per-cell", type=int, default=8)
ap.add_argument("--seed", type=int, default=20261203)
ap.add_argument("--out", default="artifacts/audit/audit_sheet_v2.csv")
a = ap.parse_args()
tasks = {tk.task_id: tk for tk, _ in generate_all()}
frames, text = [], {}
for tpath in a.tables:
    t = Path(tpath)
    rd = t.parents[1] / "runs" / t.stem
    d = pd.read_csv(t)
    d = d[(d.view == "free_generation") & d.gold_resolvable].copy()
    d["run"] = t.stem
    frames.append(d)
    for line in (rd / "cache.jsonl").read_text(encoding="utf-8").splitlines():
        r = json.loads(line)
        if r["status"] == "ok":
            text[(r["model"], r["prompt_sha"])] = r["text"]
rows = pd.concat(frames, ignore_index=True)
shuf = rows.sample(frac=1, random_state=a.seed)
picks = shuf[shuf.groupby(["model", "mapping_status"]).cumcount() < a.per_cell].sample(frac=1, random_state=a.seed).reset_index(drop=True)
sheet, key = [], []
for i, r in picks.iterrows():
    tk = tasks[r.task_id]
    sha = hashlib.sha256(render(tk, "free_generation", 0).encode()).hexdigest()
    aid = f"B{i:03d}"
    sheet.append({"audit_id": aid, "study": tk.scenario, "plan_text": text[(r.model, sha)], "ann1": "", "ann2": ""})
    key.append({"audit_id": aid, "run": r.run, "task_id": r.task_id, "model": r.model, "mechanism": r.mechanism,
                "extractor_label": r.procedure if isinstance(r.procedure, str) else r.mapping_status, "mapping_status": r.mapping_status})
out = Path(a.out)
out.parent.mkdir(parents=True, exist_ok=True)
pd.DataFrame(sheet).to_csv(out, index=False)
keyp = out.with_name(out.stem + "_KEY.csv")
pd.DataFrame(key).to_csv(keyp, index=False)
print(len(sheet), "outputs ->", out, "| key (annotators must not see):", keyp)
print(picks.groupby(["model", "mapping_status"]).size().unstack(fill_value=0))
