"""P3 blinded mapping-audit sheet: ~150 free-generation plans stratified by the extractor's mapping status.
Usage: python scripts/make_audit_sheet_p3.py artifacts/tables/p3-*.csv [--seed 20261207] [--out artifacts/audit/audit_p3.csv]
Quotas per status (extraction_failure: all). Within a status the draw is a seeded shuffle over all models and
mechanisms, so every model is covered in proportion to how often it lands in that status. Fault-condition rows only
are NOT filtered: controls are audited too, because mapping errors on controls change the control-side validity rate.
Annotator sheet columns: audit_id, mechanism, study, plan_text, options, ann1, ann2. It shows no extractor label, no
condition, no model. Each annotator must fill their own copy (ann1 / ann2) independently. The _KEY file (audit_id ->
run, task_id, model, condition, extractor label, status, stratum size) is for scoring only; annotators must not see it.
Label space = the mechanism's registry procedure ids plus underspecified | unsupported_procedure | contradictory,
the same space as the extractor, so the labels are directly comparable (see docs/audit_protocol_p3.md)."""
import argparse
import hashlib
import json
from pathlib import Path

import pandas as pd

from statvalid.freeze import p3_tasks
from statvalid.procedures.registry import procedures
from statvalid.rendering import render

QUOTA = {"specified_supported": 45, "specified_invalid": 35, "underspecified": 20, "unsupported_procedure": 20,
         "contradictory": 20, "extraction_failure": 999}
EXTRA = ["underspecified", "unsupported_procedure", "contradictory"]

ap = argparse.ArgumentParser()
ap.add_argument("tables", nargs="+")
ap.add_argument("--seed", type=int, default=20261207)
ap.add_argument("--out", default="artifacts/audit/audit_p3.csv")
a = ap.parse_args()
tasks = {tk.task_id: tk for tk, _ in p3_tasks()}
frames, text = [], {}
for tpath in a.tables:
    t = Path(tpath)
    d = pd.read_csv(t)
    d = d[(d.view == "free_generation") & d.gold_resolvable].copy()
    d["run"] = t.stem
    frames.append(d)
    for line in (t.parents[1] / "runs" / t.stem / "cache.jsonl").read_text(encoding="utf-8").splitlines():
        r = json.loads(line)
        if r["status"] == "ok":
            text[(r["model"], r["prompt_sha"])] = r["text"]
rows = pd.concat(frames, ignore_index=True)
shuf = rows.sample(frac=1, random_state=a.seed)
shuf["q"] = shuf.mapping_status.map(QUOTA)
picks = shuf[shuf.groupby("mapping_status").cumcount() < shuf.q].sample(frac=1, random_state=a.seed).reset_index(drop=True)
size = rows.mapping_status.value_counts().to_dict()
sheet, key = [], []
for i, r in picks.iterrows():
    tk = tasks[r.task_id]
    sha = hashlib.sha256(render(tk, "free_generation", 0, plan_schema="v2" if r.mechanism in ("collider", "preprocessing") else "v1").encode()).hexdigest()
    body = text.get((r.model, sha)) or text.get((r.model, hashlib.sha256(render(tk, "free_generation", 0).encode()).hexdigest()))
    if body is None:
        raise SystemExit(f"no cached plan text for {r.task_id} {r.model}")
    aid = f"P{i:03d}"
    opts = " | ".join(list(procedures(r.mechanism)) + EXTRA)
    sheet.append({"audit_id": aid, "mechanism": r.mechanism, "study": tk.scenario, "plan_text": body, "options": opts,
                  "ann1": "", "ann2": ""})
    lab = r.procedure if isinstance(r.procedure, str) else r.mapping_status
    key.append({"audit_id": aid, "run": r.run, "task_id": r.task_id, "model": r.model, "mechanism": r.mechanism,
                "condition": r.condition, "extractor_label": lab, "mapping_status": r.mapping_status,
                "stratum_size": size[r.mapping_status]})
out = Path(a.out)
out.parent.mkdir(parents=True, exist_ok=True)
pd.DataFrame(sheet).to_csv(out, index=False)
pd.DataFrame(key).to_csv(out.with_name(out.stem + "_KEY.csv"), index=False)
print(len(sheet), "plans ->", out)
print(pd.DataFrame(key).groupby(["mapping_status"]).agg(n=("audit_id", "size"), stratum=("stratum_size", "first")))
print(pd.DataFrame(key).groupby(["model"]).size())
