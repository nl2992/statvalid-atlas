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
