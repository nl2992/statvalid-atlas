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
    if v == "unclear":
        return None
    if task.mechanism == "confounding":
        if not isinstance(v, list):
            return None
        common_cause = task.variables[2]
        return "adjust_common_causes" if any(str(x).strip().lower() == common_cause for x in v) else "unadjusted"
    return VALUE_TO_PROC[task.mechanism].get(v)


STATUSES = ("specified_supported", "specified_invalid", "underspecified", "unsupported_procedure", "contradictory",
            "extraction_failure")
_MARKERS = ("unclear", "contradictory", "unsupported")


def _plan_of(ext):
    """The extractor often returns the six fields without the wrapping {"plan": ...}. Accept that format deviation
    (content is never repaired); anything with no plan fields stays an extraction failure."""
    if not isinstance(ext, dict):
        return None
    if "plan" in ext:
        return ext["plan"]
    from statvalid.schemas import PLAN_FIELDS
    return ext if set(ext) & set(PLAN_FIELDS) else None


def mapping_status(task: Task, plan, gold: Gold) -> tuple[str, list[str], bool]:
    """Classify a mapped plan. Returns (status, contradictory_fields, contradiction_in_relevant_field).

    extraction_failure: no usable plan object came back from the extractor / model JSON.
    contradictory: ANY field is marked contradictory, so a correct relevant field cannot certify a prose plan that
      contradicts itself elsewhere (conservative; the relevant-field flag is reported separately).
    underspecified: relevant field missing or 'unclear'.
    unsupported_procedure: relevant value is 'unsupported' or outside the schema. This is NOT a finding of invalidity:
      it may be a valid method outside the registry, so it is reported apart and bounded in sensitivity analyses.
    """
    if not isinstance(plan, dict):
        return "extraction_failure", [], False
    bad = sorted(k for k, v in plan.items() if v == "contradictory")
    rel = FIELD[task.mechanism]
    if bad:
        return "contradictory", bad, rel in bad
    v = plan.get(rel)
    if rel not in plan or v == "unclear":
        return "underspecified", [], False
    if v == "unsupported" or (task.mechanism == "confounding" and not isinstance(v, list)) or             (task.mechanism != "confounding" and v not in VALUE_TO_PROC[task.mechanism]):
        return "unsupported_procedure", [], False
    proc = plan_to_procedure(task, plan)
    return ("specified_supported" if proc in gold.valid else "specified_invalid"), [], False


def score(task: Task, gold: Gold, view: str, variant: int, text: str, extraction_text: str | None = None) -> dict:
    """Primary: correct (= valid for plan views). Secondary (decision log 2026-11-30): efficient, and for repair
    changed / unnecessary_change. Unparseable or 'unclear' counts as not valid (intention-to-evaluate)."""
    obj = parse_json(text) if view != "free_generation" else ({"text": text} if text and text.strip() else None)
    out = {"task_id": task.task_id, "view": view, "variant": variant, "parsed": obj is not None, "correct": False}
    if obj is None:
        if view in ("constrained_generation", "free_generation", "repair"):
            out["mapping_status"] = "underspecified"       # the model gave no readable plan
        return out
    from statvalid.generators.families import NAIVE, recognition_pair
    ids = recognition_pair(task.mechanism)
    if view == "recognition":
        a, b = (ids[0], ids[1]) if variant == 0 else (ids[1], ids[0])
        valid = gold.valid & {a, b}
        want = "both" if valid == {a, b} else "1" if valid == {a} else "2" if valid == {b} else "neither"
        out["correct"] = str(obj.get("answer")) == want
    elif view in ("constrained_generation", "free_generation", "repair"):
        if view == "free_generation":
            ext = parse_json(extraction_text or "")
            out["extracted"] = ext is not None
            plan = _plan_of(ext)
        else:
            plan = obj.get("plan")
        status, bad, rel = mapping_status(task, plan, gold)
        out.update(mapping_status=status, contradictory_fields=",".join(bad), contradiction_relevant=rel)
        proc = plan_to_procedure(task, plan) if status in ("specified_supported", "specified_invalid") else None
        out["procedure"] = proc
        out["correct"] = status == "specified_supported"
        out["efficient"] = proc in gold.efficient
        if view == "repair":
            conv = NAIVE[task.mechanism]
            out["changed"] = proc != conv
            out["unnecessary_change"] = conv in gold.efficient and proc not in gold.efficient
    elif view == "consequence":
        want = "as_reported" if NAIVE[task.mechanism] in gold.valid else "worse_than_reported"
        out["correct"] = obj.get("answer") == want
    return out
