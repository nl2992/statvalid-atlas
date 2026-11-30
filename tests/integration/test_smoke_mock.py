"""Mock end-to-end smoke: generate -> gold -> render -> mock provider -> parse -> score (spec §9 Stage 0)."""
import pytest

from statvalid.providers import MockProvider
from statvalid.runner import run

DRAWS = 400   # tiny deterministic simulation for CI


@pytest.fixture(scope="module")
def results():
    return {p: run(MockProvider(p), draws=DRAWS) for p in ("careful", "naive", "garbage")}


def test_call_count_and_parsing(results):
    for p, d in results.items():
        assert len(d) == 120 * 5                         # 4 views, recognition in both orders
        assert d.parsed.all() == (p != "garbage")
    assert not results["garbage"].correct.any()          # intention-to-evaluate: unparseable counts as wrong


def test_careful_generates_valid_procedures(results):
    d = results["careful"]
    g = d[(d.view == "generation") & d.gold_resolvable]
    assert g.correct.all(), g[~g.correct][["family_id", "procedure"]]


def test_naive_fails_exactly_on_faults(results):
    d = results["naive"]
    g = d[(d.view == "generation") & d.gold_resolvable]
    assert not g[g.condition == "fault"].correct.any()
    assert g[g.condition == "valid_control"].correct.all()


def test_recognition_counterbalanced(results):
    d = results["careful"]
    r = d[(d.view == "recognition") & d.gold_resolvable & (d.condition == "fault")]
    assert r.correct.all() and set(r.variant) == {0, 1}


def test_cache_reuses_answers(tmp_path):
    path = tmp_path / "cache.jsonl"
    run(MockProvider("careful"), draws=50, mechanisms=["multiplicity"], cache_path=path)
    n = len(path.read_text().splitlines())
    run(MockProvider("careful"), draws=50, mechanisms=["multiplicity"], cache_path=path)
    assert n == 20 * 5 and len(path.read_text().splitlines()) == n   # every prompt is distinct
