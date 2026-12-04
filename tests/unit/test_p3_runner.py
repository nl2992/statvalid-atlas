from statvalid.generators.structural import generate_structural
from statvalid.providers import MockProvider
from statvalid.rendering import P3_VIEWS
from statvalid.runner import run


def test_run_accepts_p3_pairs_and_views_and_scores_them():
    pairs = generate_structural()[:4]
    df = run(MockProvider("careful"), draws=300, pairs=pairs, views=P3_VIEWS, evaluator_version="e0.3")
    assert set(df.view) == set(P3_VIEWS)
    assert len(df) == 4 * 2 * 2                      # 4 tasks x 2 views x 2 variants
    assert df.lineage_id.str.contains("corr|ragged").all()


def test_careful_mock_is_right_on_faults_and_wrong_on_controls_for_p3_views():
    from statvalid.generators.families import generate_all
    pairs = generate_all()
    df = run(MockProvider("careful"), draws=300, pairs=pairs, views=P3_VIEWS, evaluator_version="e0.3")
    ok = df[df.gold_resolvable]
    assert ok[ok.condition == "fault"].groupby("view").correct.mean().min() == 1.0
    assert ok[ok.condition == "valid_control"].groupby("view").correct.mean().max() <= 0.55
