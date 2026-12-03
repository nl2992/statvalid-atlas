"""Mock end-to-end smoke: generate -> gold -> render -> mock provider (+ extraction) -> parse -> score (spec §9 Stage 0)."""
import pytest

from statvalid.providers import MockProvider
from statvalid.runner import run

DRAWS = 400   # tiny deterministic simulation for CI
PLAN_VIEWS = ("constrained_generation", "free_generation")


@pytest.fixture(scope="module")
def results():
    return {p: run(MockProvider(p), draws=DRAWS) for p in ("careful", "naive", "garbage")}


def _ok(d):
    return d[d.gold_resolvable]


def test_call_count_parsing_and_extraction_logged(results):
    for p, d in results.items():
        assert len(d) == 120 * 6                         # 5 views, recognition in both orders
        fg = d[d.view == "free_generation"]
        assert (fg.extractor == f"mock-{p}").all() and (fg.extraction_prompt == "x0.2").all()
        assert d[d.view != "free_generation"].parsed.all() == (p != "garbage")
    assert not results["garbage"].correct.any()          # intention-to-evaluate: unparseable counts as wrong


def test_careful_plans_valid_in_both_generation_views(results):
    d = _ok(results["careful"])
    for v in PLAN_VIEWS:
        g = d[d.view == v]
        assert g.correct.all(), (v, g[~g.correct][["family_id", "procedure"]])


def test_naive_fails_exactly_on_faults(results):
    d = _ok(results["naive"])
    for v in PLAN_VIEWS:
        g = d[d.view == v]
        assert not g[g.condition == "fault"].correct.any()
        assert g[g.condition == "valid_control"].correct.all()


def test_efficiency_penalises_conservatism_where_it_costs(results):
    """Careful = always the reference: valid everywhere, but inefficient exactly where the declared controls make
    the reference costly (leakage: dropping an available leading indicator; model selection: splitting 2n labels)."""
    d = _ok(results["careful"])
    g = d[d.view == "constrained_generation"]
    ineff = set(g[~g.efficient.astype(bool)].family_id.str.split("-").str[0])
    assert ineff == {"leakage", "model_selection"}
    assert (g[~g.efficient.astype(bool)].condition == "valid_control").all()
    r = d[d.view == "repair"]
    assert set(r[r.unnecessary_change.astype(bool)].family_id.str.split("-").str[0]) == {"leakage", "model_selection"}
    n = _ok(results["naive"])
    gn = n[(n.view == "constrained_generation") & (n.condition == "valid_control")]
    assert set(gn[~gn.efficient.astype(bool)].mechanism) == {"confounding"}   # unadjusted is valid but wider


def test_recognition_counterbalanced(results):
    d = results["careful"]
    r = d[(d.view == "recognition") & d.gold_resolvable & (d.condition == "fault")]
    assert r.correct.all() and set(r.variant) == {0, 1}


def test_cache_reuses_answers(tmp_path):
    path = tmp_path / "cache.jsonl"
    run(MockProvider("careful"), draws=50, mechanisms=["multiplicity"], cache_path=path)
    n = len(path.read_text().splitlines())
    run(MockProvider("careful"), draws=50, mechanisms=["multiplicity"], cache_path=path)
    assert n == 20 * 7 and len(path.read_text().splitlines()) == n   # 6 prompts + 1 extraction per task, all distinct
