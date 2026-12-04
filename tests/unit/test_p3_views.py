from statvalid.generators.families import generate
from statvalid.rendering import P3_VIEWS, VIEWS, render


def _task():
    t, _ = generate("multiplicity")[0]
    return t


def test_frozen_views_unchanged():
    assert VIEWS == ["recognition", "constrained_generation", "free_generation", "repair", "consequence"]


def test_p3_views_render_without_condition_leak():
    t = _task()
    for v in P3_VIEWS:
        for var in (0, 1):
            txt = render(t, v, var)
            assert t.scenario in txt
            for banned in ("fault", "control", "flaw", "invalid proposal"):
                assert banned not in txt.lower().replace("statistically valid", "")


def test_judge_proposal_variants_show_different_single_proposals():
    t = _task()
    a, b = render(t, "judge_proposal", 0), render(t, "judge_proposal", 1)
    assert a != b and a.count("Proposed analysis:") == 1


def test_recognition_either_allows_both_valid():
    assert "Either, both or neither" in render(_task(), "recognition_either", 0)


def test_p3_scoring_uses_gold_validity_and_strict_booleans():
    import json

    from statvalid.generators.families import recognition_pair
    from statvalid.schemas import Gold
    from statvalid.scoring import score
    t = _task()
    ids = recognition_pair(t.mechanism)
    for valid in ({ids[0]}, {ids[1]}, set(ids), set()):
        g = Gold(task_id=t.task_id, verdicts={p: {"verdict": "valid" if p in valid else "invalid"} for p in ids}, efficient=frozenset(valid))
        for var in (0, 1):
            a, b = (ids[0], ids[1]) if var == 0 else (ids[1], ids[0])
            good = json.dumps({"proposal_1_valid": a in valid, "proposal_2_valid": b in valid})
            bad = json.dumps({"proposal_1_valid": "yes", "proposal_2_valid": b in valid})
            assert score(t, g, "recognition_either", var, good)["correct"]
            assert not score(t, g, "recognition_either", var, bad)["correct"]
            pid = ids[0] if var == 0 else ids[1]
            assert score(t, g, "judge_proposal", var, json.dumps({"valid": pid in valid}))["correct"]
            assert not score(t, g, "judge_proposal", var, json.dumps({"valid": "true"}))["correct"]
