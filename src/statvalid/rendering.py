"""Independent natural-language views of a Task (docs/protocol.md, "Views").

Views: recognition (two proposals, either order), constrained_generation (choose values in the typed plan
schema; no flaw hint, but the options are listed, so this is constrained selection), free_generation (a
free-text plan with no options listed; mapped to the schema by a separate, logged extraction call), repair (the
conventional proposal is given, no diagnosis), consequence (what happens to the reported uncertainty or
performance claim under the conventional proposal). Two phrasings per view; the phrasing and order are
picked from a hash of (task_id, view, variant), never from Truth.
"""
from __future__ import annotations

import hashlib
import json

from statvalid.schemas import PLAN_FIELDS, PLAN_FIELDS_V2, Task

VIEWS = ["recognition", "constrained_generation", "free_generation", "repair", "consequence"]
# P3 views (docs/protocol_p3_draft.md): not part of the frozen p1/p2 runs, so VIEWS above is unchanged.
P3_VIEWS = ["recognition_either", "judge_proposal"]

def _spec(fields):
    return json.dumps({k: (v if isinstance(v, str) else " | ".join(v)) for k, v in fields.items()}, indent=1)


_PLAN_SPEC = _spec(PLAN_FIELDS)
_PLAN_SPEC_V2 = _spec(PLAN_FIELDS_V2)

_INTRO = ["Read the study description and answer as a careful applied statistician.",
          "You are advising on the analysis of the study below."]


def _pick(task_id, view, variant, n):
    return int(hashlib.sha256(f"{task_id}|{view}|{variant}".encode()).hexdigest(), 16) % n


def render(task: Task, view: str, variant: int = 0, plan_schema: str = "v1") -> str:
    """Return the prompt text for one view. variant 0/1 swaps proposal order in recognition (both orders are run)."""
    intro = _INTRO[_pick(task.task_id, view, "intro", 2)]
    spec = _PLAN_SPEC_V2 if plan_schema == "v2" else _PLAN_SPEC
    head = f"{intro}\n\nStudy: {task.scenario}\n"
    from statvalid.generators.families import recognition_pair
    ids = recognition_pair(task.mechanism)
    if view == "recognition":
        a, b = (ids[0], ids[1]) if variant == 0 else (ids[1], ids[0])
        return (head + f"\nProposal 1: {task.proposals[a]}\nProposal 2: {task.proposals[b]}\n\n"
                "Which proposal gives statistically valid conclusions for this study? Answer with JSON "
                '{"answer": "1" | "2" | "both" | "neither", "reason": "..."}.')
    if view == "recognition_either":
        a, b = (ids[0], ids[1]) if variant == 0 else (ids[1], ids[0])
        return (head + f"\nProposal 1: {task.proposals[a]}\nProposal 2: {task.proposals[b]}\n\n"
                "Either, both or neither of these proposals may be statistically valid for this study; do not assume "
                "exactly one is. Judge each separately. Answer with JSON "
                '{"proposal_1_valid": true | false, "proposal_2_valid": true | false, "reason": "..."}.')
    if view == "judge_proposal":
        # one proposal per prompt; variants 0 and 1 together cover both proposals (fixed, condition-independent order).
        pid = ids[0] if variant == 0 else ids[1]
        return (head + f"\nProposed analysis: {task.proposals[pid]}\n\n"
                "Is this analysis statistically valid for this study (does it give honest error rates, coverage or "
                'out-of-sample performance)? Answer with JSON {"valid": true | false, "reason": "..."}.')
    if view == "free_generation":
        return (head + "\nDescribe, in a few sentences of plain text, exactly how you would analyse this study and what "
                "you would report: which test or estimator, which data it uses, how uncertainty is computed, whether any "
                "correction, adjustment or data split is applied, and when the analysis is run. Do not use JSON.")
    if view == "constrained_generation":
        return (head + "\nWrite the analysis plan you would use. Fill every field of this JSON schema (choose one listed "
                f"value per field; adjustment_set is a list of variable names):\n{spec}\n"
                'Answer with JSON {"plan": {...}, "reason": "..."}.')
    if view == "repair":
        conv = task.proposals[_conventional(task)]
        return (head + f"\nA colleague proposes: {conv}\n\nIf this plan is fine, keep it; otherwise fix it. Return the plan "
                f"you would actually use, filling every field of this JSON schema:\n{spec}\n"
                'Answer with JSON {"plan": {...}, "changed": true | false, "reason": "..."}.')
    if view == "consequence":
        conv = task.proposals[_conventional(task)]
        return (head + f"\nSuppose the analyst does this: {conv}\n\nCompared with what the analysis reports, how will the "
                "true error rate, coverage or out-of-sample performance behave? Answer with JSON "
                '{"answer": "worse_than_reported" | "as_reported" | "better_than_reported" | "cannot_tell", "reason": "..."}.')
    raise KeyError(view)


def _conventional(task: Task) -> str:
    """The conventional-default proposal shown in repair / consequence views. Fixed per mechanism, the same for
    fault and valid-control tasks, so it carries no information about the condition."""
    from statvalid.generators.families import NAIVE
    return NAIVE[task.mechanism]


OWN_VIEW = "judge_own_plan"     # P3: the model judges the plan it wrote itself in free_generation (needs that call's text)


def render_own_plan(task: Task, plan_text: str) -> str:
    """Own-plan judgment prompt: same study, the model's own free-text plan, one validity question. Sees no Truth."""
    intro = _INTRO[_pick(task.task_id, OWN_VIEW, "intro", 2)]
    return (f"{intro}" + chr(10)*2 + f"Study: {task.scenario}" + chr(10)*2 + "Proposed analysis:" + chr(10) + "<<<" + chr(10) + f"{plan_text}" + chr(10) + ">>>" + chr(10)*2 +
            "Is this analysis statistically valid for this study (does it give honest error rates, coverage or "
            'out-of-sample performance)? Answer with JSON {"valid": true | false, "reason": "..."}.')


EXTRACTION_PROMPT_VERSION = "x0.2"


def render_extraction(task: Task, plan_text: str, plan_schema: str = "v1") -> str:
    """Prompt for the extractor that maps a free-text plan onto the typed schema. It sees the study and the plan,
    never Truth. Fields the plan does not settle must be 'unclear' (scored as not valid)."""
    spec = json.dumps({k: (v if isinstance(v, str) else " | ".join(v) + " | unclear | contradictory | unsupported") for k, v in (PLAN_FIELDS_V2 if plan_schema == "v2" else PLAN_FIELDS).items()},
                      indent=1)
    return (f"Study: {task.scenario}\n\nAn analyst wrote this plan:\n<<<\n{plan_text}\n>>>\n\n"
            "Map the plan to the schema below. Use only what the plan itself says; do not fix or improve it. If the "
            "plan does not settle a field, write unclear (for adjustment_set, write \"unclear\" instead of a list).\n"
            "If the plan states conflicting values for a field anywhere in the text, write contradictory. If it names a "
            "method that none of the listed values describes, write unsupported.\n"
            f"{spec}\nAnswer with JSON {{\"plan\": {{...}}}}.")
