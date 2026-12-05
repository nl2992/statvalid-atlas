import pytest

from statvalid.generators.structural_v2 import generate_v2
from statvalid.providers import MockProvider
from statvalid.rendering import P3_VIEWS, VIEWS, render
from statvalid.runner import run

PAIRS = [p for p in generate_v2() if p[0].mechanism == "collider"]    # collider is cheap to simulate


def test_v2_schema_only_when_asked():
    t = PAIRS[0][0]
    assert "covariate_timing" not in render(t, "constrained_generation", 0)
    assert "covariate_timing" in render(t, "constrained_generation", 0, "v2")


@pytest.mark.parametrize("policy,expect", [("careful", 1.0), ("naive", None)])
def test_mock_end_to_end_on_collider(policy, expect):
    df = run(MockProvider(policy), draws=1500, pairs=PAIRS, views=VIEWS + P3_VIEWS, plan_schema="v2", extractor=MockProvider(policy))
    plans = df[df.view.isin(["constrained_generation", "free_generation", "repair"]) & (df.condition == "fault") & df.gold_resolvable]
    if policy == "careful":
        assert plans.correct.mean() == 1.0 and (plans.mapping_status.dropna() == "specified_supported").all()
    else:
        assert plans.correct.mean() == 0.0


def test_collider_plan_is_inconsistent_if_it_adjusts_for_the_late_covariate():
    from statvalid.scoring import plan_to_procedure
    t = PAIRS[0][0]
    late = t.variables[2]
    ok = {"covariate_timing": "only_before_exposure", "adjustment_set": []}
    bad = {"covariate_timing": "only_before_exposure", "adjustment_set": [late]}
    assert plan_to_procedure(t, ok) == "adjust_pre_exposure"
    assert plan_to_procedure(t, bad) == "adjust_all_measured"


def test_p3_analysis_runs_on_mock_rows():
    from statvalid.analysis import summarise
    rows = []
    for pol in ("careful", "naive"):
        rows.append(run(MockProvider(pol), draws=1500, pairs=PAIRS, views=["recognition_either", "free_generation"],
                        plan_schema="v2", extractor=MockProvider(pol)))
    import pandas as pd
    s = summarise(pd.concat(rows), B=200, rec_view="recognition_either")
    assert "fault_only" in s


def test_own_plan_judgment_scores_against_the_mapped_plan():
    from statvalid.rendering import OWN_VIEW
    for pol, plan_valid in (("careful", True), ("naive", False)):
        df = run(MockProvider(pol), draws=1500, pairs=PAIRS, views=["free_generation", OWN_VIEW], plan_schema="v2",
                 extractor=MockProvider(pol))
        own = df[df.view == OWN_VIEW]
        assert len(own) == len(PAIRS) and own.own_plan_evaluable.all()
        if pol == "careful":                 # careful plan is valid on faults and the careful mock calls it valid
            assert own[own.condition == "fault"].correct.all()
        else:                                # naive mock writes a naive plan and calls it valid: always wrong on faults
            assert not own[own.condition == "fault"].correct.any()


def test_own_plan_summary_in_analysis():
    import pandas as pd
    from statvalid.analysis import summarise
    from statvalid.rendering import OWN_VIEW
    rows = [run(MockProvider(p), draws=1500, pairs=PAIRS, views=["recognition_either", "free_generation", OWN_VIEW],
                plan_schema="v2", extractor=MockProvider(p)) for p in ("careful", "naive")]
    s = summarise(pd.concat(rows), B=100, rec_view="recognition_either")["own_plan"]
    assert s["n_evaluable"] > 0 and s["accept_rate_valid"] == 1.0 and s["flag_rate_invalid"] == 0.0
