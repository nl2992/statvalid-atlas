"""No gold in prompts: latent DGP values, seeds, family IDs and condition labels never reach a rendered view or task ID."""
import json
import re

import pytest

from statvalid.generators.families import MECHANISMS, generate, generate_all
from statvalid.rendering import VIEWS, render, render_extraction

PAIRS = generate_all()


def _latent_tokens(latent):
    """String forms of latent-only numbers (sizes that are disclosed on purpose are excluded)."""
    disclosed = {"k", "n_max", "clusters", "per_cluster", "n_train", "n_test", "n", "n_eval", "looks"}
    toks = set()
    for k, v in latent.items():
        if k in disclosed or isinstance(v, bool):
            continue
        for x in (v if isinstance(v, list) else [v]):
            if isinstance(x, float) and x not in (0.0, 1.0):
                toks |= {repr(x), f"{x:.2f}", f"{x:g}"}
    return toks


@pytest.mark.parametrize("task,truth", PAIRS, ids=[t.family_id for _, t in PAIRS])
def test_prompts_hold_no_truth(task, truth):
    texts = [render(task, v, var) for v in VIEWS for var in ((0, 1) if v == "recognition" else (0,))]
    texts.append(render_extraction(task, "PLACEHOLDER PLAN"))
    blob = "\n".join(texts)
    for tok in _latent_tokens(truth.latent):
        assert not re.search(rf"(?<![\d.]){re.escape(tok)}(?![\d])", blob), tok
    for leak in (truth.family_id, str(truth.eval_seed), truth.condition, "valid_control", "fault"):
        assert leak not in blob
        assert leak not in task.task_id
    # the shared plan schema names every mechanism's field identically in every prompt; the task-specific
    # text (scenario, task ID) must not name the mechanism
    assert task.mechanism.replace("_", " ") not in task.scenario.lower() and task.mechanism not in task.task_id


def test_task_ids_unique_and_opaque():
    ids = [t.task_id for t, _ in PAIRS]
    assert len(set(ids)) == len(ids) and all(re.fullmatch(r"[0-9a-f]{12}", i) for i in ids)


@pytest.mark.parametrize("mech", MECHANISMS)
def test_prompt_format_does_not_depend_on_condition(mech):
    """Same view skeleton (everything except the scenario) for fault and control tasks of a mechanism."""
    skel = set()
    for task, truth in generate(mech):
        for v in VIEWS:
            skel.add((v, render(task, v).replace(task.scenario, "<S>").split("\n", 1)[1]))
    by_view = {}
    for v, s in skel:
        by_view.setdefault(v, set()).add(s)
    assert all(len(s) == 1 for s in by_view.values()), {v: len(s) for v, s in by_view.items()}


def test_generator_is_deterministic():
    a = [(t.task_id, t.scenario, json.dumps(tr.latent, sort_keys=True)) for t, tr in generate_all()]
    b = [(t.task_id, t.scenario, json.dumps(tr.latent, sort_keys=True)) for t, tr in generate_all()]
    assert a == b and len(a) == 120


def test_scenarios_unique():
    s = [t.scenario for t, _ in PAIRS]
    assert len(set(s)) == len(s)
