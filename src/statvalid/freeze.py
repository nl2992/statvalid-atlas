"""Hash of every prompt the pilot can emit (all tasks x views x variants, plus the extraction template), so a
frozen config can pin the exact prompt text."""
from __future__ import annotations

import hashlib

from statvalid.generators.families import generate_all
from statvalid.rendering import VIEWS, render, render_extraction, render_own_plan


def prompt_hash() -> str:
    h = hashlib.sha256()
    for t, _ in generate_all():
        for v in VIEWS:
            for var in ((0, 1) if v == "recognition" else (0,)):
                h.update(render(t, v, var).encode())
        h.update(render_extraction(t, "<plan>").encode())
    return h.hexdigest()


def run_id(name: str, config_bytes: bytes) -> str:
    """Date-free, so a resumed run lands on the same ledger and the attempt cap carries over."""
    return f"{name}-{hashlib.sha256(config_bytes).hexdigest()[:8]}"


P3_VIEWS_RUN = ["recognition_either", "judge_proposal", "free_generation", "constrained_generation", "judge_own_plan"]


def p3_tasks():
    """The 54 confirmatory P3 tasks: g0.3-structural (24) + g0.3-v2 (24) + 6 cue-matched collider controls + 6 cue-matched multiplicity controls."""
    from statvalid.generators.structural import generate_structural
    from statvalid.generators.structural_v2 import generate_counter, generate_counter_mult, generate_v2
    return generate_structural() + generate_v2() + generate_counter() + generate_counter_mult()


def p3_calls_per_task() -> int:
    """recognition_either x2 orders, judge_proposal x2 proposals, free_generation 1 + 1 extraction, constrained 1,
    judge_own_plan 1 (its prompt embeds the model's own plan, so only the template is hashed)."""
    return 2 + 2 + 2 + 1 + 1


def p3_prompt_hash() -> str:
    """Hash of every P3 prompt (60 tasks x P3 views x variants, plan schema v2) plus the v2 extraction template."""
    from statvalid.rendering import P3_VIEWS  # noqa: F401  (rendering supports them)
    h = hashlib.sha256()
    for t, _ in p3_tasks():
        h.update(render_own_plan(t, "<plan>").encode())
        for v in [x for x in P3_VIEWS_RUN if x != "judge_own_plan"]:
            for var in ((0, 1) if v in ("recognition_either", "judge_proposal") else (0,)):
                h.update(render(t, v, var, "v2").encode())
        h.update(render_extraction(t, "<plan>", "v2").encode())
    return h.hexdigest()


def p3_task_digest() -> str:
    """Digest of task ids and gold-relevant latents, so the task set cannot change silently after the freeze."""
    import json
    h = hashlib.sha256()
    for t, tr in sorted(p3_tasks(), key=lambda p: p[0].task_id):
        h.update(json.dumps([t.task_id, t.scenario, tr.condition, tr.latent, tr.eval_seed], sort_keys=True).encode())
    return h.hexdigest()
