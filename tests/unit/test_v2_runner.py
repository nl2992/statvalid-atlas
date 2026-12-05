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
