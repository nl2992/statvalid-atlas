"""Write configs/pilot/p3-draft.yaml: the P3 plan with hashes and caps computed, status draft (NOT frozen).
Nothing is run. Freezing means: human review of the 60 tasks, an independent extractor and the model list filled in,
status changed to frozen by a decision-log entry, and a P3 runner that checks p3_prompt_hash / p3_task_digest."""
from pathlib import Path

import yaml

from statvalid.freeze import P3_VIEWS_RUN, p3_calls_per_task, p3_prompt_hash, p3_task_digest, p3_tasks

ROOT = Path(__file__).resolve().parents[1]
n_tasks = len(p3_tasks())
calls = p3_calls_per_task()
n_models = 6    # placeholder: the six local models scored in P1/P2; replaced when the model list is frozen
planned = n_tasks * calls * n_models
cfg = {
    "name": "p3-draft",
    "status": "draft_not_frozen",
    "note": "No model call may be made from this file. Fields marked TBD block the freeze.",
    "generator": "g0.3-structural + g0.3-v2",
    "evaluator": "e0.3",
    "plan_schema": "v2",
    "tasks": n_tasks,
    "task_digest": p3_task_digest(),
    "views": P3_VIEWS_RUN,
    "calls_per_task_model": calls,
    "prompt_sha256": p3_prompt_hash(),
    "primary_endpoint": "delta_F (fault-only R - G, lineage-clustered, mechanism-stratified paired bootstrap)",
    "recognition_R": "recognition_either: both proposals judged correctly in both orders; judge_proposal reported as a robustness view",
    "confirmatory_split": "all 60 tasks are new lineages; the 30 g0.2 lineages stay exploratory",
    "decoding": {"temperature": 0.0, "seed": 0, "max_tokens": 512, "num_ctx": 4096},
    "gold_draws": 10000,    # confirmatory commitment (decision log 2026-11-30)
    "analysis": {"script": "scripts/analyse_pilot.py", "bootstrap_B": 10000, "bootstrap_seed": 20261203, "unit": "lineage"},
    "extractor": "TBD: independent of every evaluated model; human audit required",
    "models": "TBD: local six plus at least one stronger model",
    "human_review": {"tasks_reviewed": False, "mapping_audit_adjudicated": False},
    "budget": {"planned_calls": planned, "max_attempts": planned + 40 * 1, "semantic_retries": False,
               "basis": f"{n_tasks} tasks x {calls} calls x {n_models} models (placeholder count); cap = planned + 40",
               "retry_policy": "predeclared transport errors only; failed attempts stay in the ledger"},
}
out = ROOT / "configs/pilot/p3-draft.yaml"
out.write_text(yaml.safe_dump(cfg, sort_keys=False), encoding="utf-8")
print(out, "tasks", n_tasks, "planned", planned, "cap", cfg["budget"]["max_attempts"])
