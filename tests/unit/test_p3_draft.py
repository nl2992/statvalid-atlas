from pathlib import Path

import yaml

from statvalid.freeze import p3_calls_per_task, p3_prompt_hash, p3_task_digest, p3_tasks, prompt_hash

CFG = Path(__file__).resolve().parents[2] / "configs/pilot/p3-draft.yaml"


def test_draft_matches_code_and_is_not_runnable():
    cfg = yaml.safe_load(CFG.read_text(encoding="utf-8"))
    assert cfg["status"] == "draft_not_frozen"
    assert cfg["tasks"] == len(p3_tasks()) == 54
    assert cfg["prompt_sha256"] == p3_prompt_hash() and cfg["task_digest"] == p3_task_digest()
    assert cfg["calls_per_task_model"] == p3_calls_per_task() == 8


def test_frozen_p1_p2_prompt_hash_unchanged():
    p1 = yaml.safe_load((CFG.parent / "p1.yaml").read_text(encoding="utf-8"))
    assert prompt_hash() == p1["prompt_sha256"]
