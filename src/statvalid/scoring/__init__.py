"""Parse model answers and score them against gold (intention-to-evaluate: unparseable = wrong)."""
from __future__ import annotations

import json
import re

from statvalid.schemas import Gold, Task

FIELD = {"multiplicity": "multiplicity_correction", "optional_stopping": "stopping_rule", "dependence": "uncertainty_method",
         "leakage": "feature_set", "model_selection": "model_selection_protocol", "confounding": "adjustment_set",
         "collider": "covariate_timing", "preprocessing": "screening_protocol"}
VALUE_TO_PROC = {
    "multiplicity": {"none": "unadjusted", "holm": "holm", "bonferroni": "bonferroni"},
    "optional_stopping": {"fixed_sample": "fixed_horizon", "stop_when_significant": "stop_when_significant"},
    "dependence": {"iid": "iid_se", "cluster_robust": "cluster_se"},
    "leakage": {"all_recorded": "all_recorded_features", "available_at_prediction_time": "forecast_time_features"},
    "model_selection": {"best_on_test": "best_on_test", "separate_validation": "select_on_validation"},
    "collider": {"all_recorded": "adjust_all_measured", "only_before_exposure": "adjust_pre_exposure"},
    "preprocessing": {"before_split": "screen_then_split", "within_training": "split_then_screen"},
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


def _adj_set(v):
    """Normalised adjustment set, or None. A bare string naming variables ("age" or "age, sex") is read as a list: a
    format tolerance only (the extractor often drops the brackets), never a content repair. Markers such as
    'unclear' are not variable names and stay None."""
    if isinstance(v, str):
        if v.strip().lower() in _MARKERS or not v.strip():
            return None
        v = [x for x in re.split(r",|;|and", v) if x.strip()]
    if not isinstance(v, list) or not all(isinstance(x, str) for x in v):
        return None
    return {x.strip().lower() for x in v}


def plan_to_procedure(task: Task, plan) -> str | None:
    """Map the mechanism-relevant plan field to a registry id; None if missing or off-schema."""
    if not isinstance(plan, dict):
        return None
    f = FIELD[task.mechanism]
    v = plan.get(f)
    if v == "unclear":
        return None
    if task.mechanism == "confounding":
        s = _adj_set(v)
        if s is None:
            return None
        common_cause = task.variables[2]
        if s == {common_cause}:
            return "adjust_common_causes"
        return "unadjusted" if not s else None     # any other non-empty set is outside the registry
    if not isinstance(v, str):
        return None
    proc = VALUE_TO_PROC[task.mechanism].get(v)
    if task.mechanism == "collider" and proc == "adjust_pre_exposure":
        # cross-field consistency: "only before exposure" cannot be credited if the plan also adjusts for the late covariate
        s = _adj_set(plan.get("adjustment_set"))
        if s and task.variables[2].lower() in s:
            return "adjust_all_measured"
    return proc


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
    from statvalid.schemas import PLAN_FIELDS_V2
    return ext if set(ext) & set(PLAN_FIELDS_V2) else None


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
    if v == "unsupported":
        return "unsupported_procedure", [], False
    if task.mechanism == "confounding":
        if plan_to_procedure(task, plan) is None:
            return "unsupported_procedure", [], False
    elif not isinstance(v, str) or v not in VALUE_TO_PROC[task.mechanism]:
        return "unsupported_procedure", [], False
    proc = plan_to_procedure(task, plan)
    return ("specified_supported" if proc in gold.valid else "specified_invalid"), [], False


def score_own_plan(text: str, gen_row: dict) -> dict:
    """Own-plan judgment, scored against the mapped validity of the plan the same model wrote. Only plans whose mapping
    status is specified_supported (valid) or specified_invalid (invalid) are evaluable; others are reported as such, not
    scored. correct = the boolean judgment equals the mapped plan's validity."""
    st = gen_row.get("mapping_status")
    obj = parse_json(text)
    v = obj.get("valid") if isinstance(obj, dict) else None
    out = {"task_id": gen_row["task_id"], "view": "judge_own_plan", "variant": 0, "parsed": isinstance(obj, dict),
           "own_plan_status": st, "own_plan_evaluable": st in ("specified_supported", "specified_invalid"),
           "judged_valid": v if isinstance(v, bool) else None, "correct": False}
    if out["own_plan_evaluable"]:
        out["own_plan_valid"] = st == "specified_supported"
        out["correct"] = bool(isinstance(v, bool) and v == out["own_plan_valid"])
    return out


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
    elif view == "recognition_either":
        a, b = (ids[0], ids[1]) if variant == 0 else (ids[1], ids[0])
        v1, v2 = obj.get("proposal_1_valid"), obj.get("proposal_2_valid")
        ok = isinstance(v1, bool) and isinstance(v2, bool)          # strict booleans; anything else is incorrect
        out["correct"] = bool(ok and v1 == (a in gold.valid) and v2 == (b in gold.valid))
    elif view == "judge_proposal":
        pid = ids[0] if variant == 0 else ids[1]
        v = obj.get("valid")
        out["correct"] = bool(isinstance(v, bool) and v == (pid in gold.valid))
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
