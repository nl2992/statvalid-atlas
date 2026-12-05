from statvalid.generators.structural_v2 import V2_VERSION, generate_v2
from statvalid.procedures.registry import MECHANISMS, evaluate
from statvalid.generators.families import MECHANISMS as G02, generate_all


def test_counts_and_no_truth_in_text():
    pairs = generate_v2()
    assert len(pairs) == 24 and len({t.task_id for t, _ in pairs}) == 24
    for t, tr in pairs:
        for banned in ("collider", "mediator", "leak", "fault", "valid_control", "latent", "post_exposure"):
            assert banned not in t.scenario.lower()


def test_gold_matches_design_fact():
    naive = {"collider": "adjust_all_measured", "preprocessing": "screen_then_split"}
    ref = {"collider": "adjust_pre_exposure", "preprocessing": "split_then_screen"}
    for t, tr in generate_v2():
        v = {p: evaluate(t.mechanism, p, tr.latent, (6000 if t.mechanism == "collider" else 1000), tr.eval_seed)["verdict"] for p in t.proposals}
        assert v[ref[t.mechanism]] == "valid"
        assert v[naive[t.mechanism]] == ("invalid" if tr.condition == "fault" else "valid"), (t.mechanism, tr.condition, v)


def test_v1_untouched():
    assert G02 == ["multiplicity", "optional_stopping", "dependence", "leakage", "model_selection", "confounding"]
    assert len(generate_all()) == 6 * 20
    assert V2_VERSION == "g0.3-v2" and {"collider", "preprocessing"} <= set(MECHANISMS)


def test_cue_matched_controls_have_a_real_efficiency_tradeoff():
    from statvalid.generators.structural_v2 import generate_counter
    from statvalid.runner import gold_for
    pairs = generate_counter()
    assert len(pairs) == 6
    for t, tr in pairs:
        assert "recorded after the outcome was measured" in t.scenario
        g = gold_for(t, tr, 3000, "e0.3")
        if g.resolvable:
            assert g.valid == {"adjust_all_measured", "adjust_pre_exposure"} and g.efficient == {"adjust_all_measured"}


def test_cue_matched_multiplicity_controls():
    from statvalid.generators.structural_v2 import generate_counter_mult
    from statvalid.runner import gold_for
    pairs = generate_counter_mult()
    assert len(pairs) == 6
    for t, tr in pairs:
        assert "reaches significance" in t.scenario and "every one of these tests" in t.scenario
        g = gold_for(t, tr, 20000, "e0.3")
        assert g.resolvable, (tr.family_id, g)
        assert g.valid == {"unadjusted", "holm", "bonferroni"}
        assert g.efficient == {"unadjusted"}
