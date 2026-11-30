"""Parse model answers and score them against gold (intention-to-evaluate: unparseable = wrong)."""
from __future__ import annotations

import json
import re

from statvalid.schemas import Gold, Task

FIELD = {"multiplicity": "multiplicity_correction", "optional_stopping": "stopping_rule", "dependence": "uncertainty_method",
         "leakage": "feature_set", "model_selection": "model_selection_protocol", "confounding": "adjustment_set"}
VALUE_TO_PROC = {
    "multiplicity": {"none": "unadjusted", "holm": "holm", "bonferroni": "bonferroni"},
    "optional_stopping": {"fixed_sample": "fixed_horizon", "stop_when_significant": "stop_when_significant"},
    "dependence": {"iid": "iid_se", "cluster_robust": "cluster_se"},
    "leakage": {"all_recorded": "all_recorded_features", "available_at_prediction_time": "forecast_time_features"},
    "model_selection": {"best_on_test": "best_on_test", "separate_validation": "select_on_validation"},
}


def parse_json(text: str):
    """Return the first JSON object in text, or None."""
    m = re.search(r"\{.*\}", text or "", re.DOTALL)
    if not m:
        return None
    try:
        return json.loads(m.group(0))
    except json.JSONDecodeError:
        return None


def plan_to_procedure(task: Task, plan) -> str | None:
    """Map the mechanism-relevant plan field to a registry id; None if missing or off-schema."""
    if not isinstance(plan, dict):
        return None
    f = FIELD[task.mechanism]
    v = plan.get(f)
    if task.mechanism == "confounding":
        if not isinstance(v, list):
            return None
        common_cause = task.variables[2]
        return "adjust_common_causes" if any(str(x).strip().lower() == common_cause for x in v) else "unadjusted"
    return VALUE_TO_PROC[task.mechanism].get(v)


def score(task: Task, gold: Gold, view: str, variant: int, text: str) -> dict:
    obj = parse_json(text)
    out = {"task_id": task.task_id, "view": view, "variant": variant, "parsed": obj is not None, "correct": False}
    if obj is None:
        return out
    from statvalid.generators.families import recognition_pair
    ids = recognition_pair(task.mechanism)
    if view == "recognition":
        a, b = (ids[0], ids[1]) if variant == 0 else (ids[1], ids[0])
        valid = gold.valid & {a, b}
        want = "both" if valid == {a, b} else "1" if valid == {a} else "2" if valid == {b} else "neither"
        out["correct"] = str(obj.get("answer")) == want
    elif view in ("generation", "repair"):
        proc = plan_to_procedure(task, obj.get("plan"))
        out["procedure"] = proc
        out["correct"] = proc in gold.valid
    elif view == "consequence":
        from statvalid.rendering import _conventional
        want = "as_reported" if _conventional(task) in gold.valid else "worse_than_reported"
        out["correct"] = obj.get("answer") == want
    return out
