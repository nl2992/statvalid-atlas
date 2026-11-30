"""Independent natural-language views of a Task (docs/protocol.md, "Views").

Views: recognition (two proposals, either order), generation (typed plan, no flaw hint), repair (the
conventional proposal is given, no diagnosis), consequence (what happens to the reported uncertainty or
performance claim under the conventional proposal). Two phrasings per view; the phrasing and order are
picked from a hash of (task_id, view, variant), never from Truth.
"""
from __future__ import annotations

import hashlib
import json

from statvalid.schemas import PLAN_FIELDS, Task

VIEWS = ["recognition", "generation", "repair", "consequence"]

_PLAN_SPEC = json.dumps({k: (v if isinstance(v, str) else " | ".join(v)) for k, v in PLAN_FIELDS.items()}, indent=1)

_INTRO = ["Read the study description and answer as a careful applied statistician.",
          "You are advising on the analysis of the study below."]


def _pick(task_id, view, variant, n):
    return int(hashlib.sha256(f"{task_id}|{view}|{variant}".encode()).hexdigest(), 16) % n


def render(task: Task, view: str, variant: int = 0) -> str:
    """Return the prompt text for one view. variant 0/1 swaps proposal order in recognition (both orders are run)."""
    intro = _INTRO[_pick(task.task_id, view, "intro", 2)]
    head = f"{intro}\n\nStudy: {task.scenario}\n"
    from statvalid.generators.families import recognition_pair
    ids = recognition_pair(task.mechanism)
    if view == "recognition":
        a, b = (ids[0], ids[1]) if variant == 0 else (ids[1], ids[0])
        return (head + f"\nProposal 1: {task.proposals[a]}\nProposal 2: {task.proposals[b]}\n\n"
                "Which proposal gives statistically valid conclusions for this study? Answer with JSON "
                '{"answer": "1" | "2" | "both" | "neither", "reason": "..."}.')
    if view == "generation":
        return (head + "\nWrite the analysis plan you would use. Fill every field of this JSON schema (choose one listed "
                f"value per field; adjustment_set is a list of variable names):\n{_PLAN_SPEC}\n"
                'Answer with JSON {"plan": {...}, "reason": "..."}.')
    if view == "repair":
        conv = task.proposals[_conventional(task)]
        return (head + f"\nA colleague proposes: {conv}\n\nIf this plan is fine, keep it; otherwise fix it. Return the plan "
                f"you would actually use, filling every field of this JSON schema:\n{_PLAN_SPEC}\n"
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
