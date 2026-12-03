import pytest

from statvalid.generators.families import generate
from statvalid.scoring import STATUSES, mapping_status, score
from statvalid.schemas import Gold

BASE = {"multiplicity_correction": "holm", "stopping_rule": "fixed_sample", "uncertainty_method": "cluster_robust",
        "feature_set": "available_at_prediction_time", "model_selection_protocol": "separate_validation",
        "adjustment_set": []}


def _task(mech):
    t, _ = generate(mech)[0]
    return t


def _gold(task, valid):
    return Gold(task.task_id, {p: {"verdict": "valid" if p in valid else "invalid"} for p in task.proposals}, frozenset())


def test_statuses_for_multiplicity():
    t = _task("multiplicity")
    g = _gold(t, {"holm", "bonferroni"})
    assert mapping_status(t, BASE, g)[0] == "specified_supported"
    assert mapping_status(t, {**BASE, "multiplicity_correction": "none"}, g)[0] == "specified_invalid"
    assert mapping_status(t, {**BASE, "multiplicity_correction": "unclear"}, g)[0] == "underspecified"
    assert mapping_status(t, {**BASE, "multiplicity_correction": "unsupported"}, g)[0] == "unsupported_procedure"
    assert mapping_status(t, {**BASE, "multiplicity_correction": "benjamini"}, g)[0] == "unsupported_procedure"
    assert mapping_status(t, {k: v for k, v in BASE.items() if k != "multiplicity_correction"}, g)[0] == "underspecified"
    assert mapping_status(t, None, g)[0] == "extraction_failure"
    assert mapping_status(t, "oops", g)[0] == "extraction_failure"


def test_contradiction_elsewhere_cannot_pass():
    t = _task("multiplicity")
    g = _gold(t, {"holm"})
    st, bad, rel = mapping_status(t, {**BASE, "stopping_rule": "contradictory"}, g)
    assert st == "contradictory" and bad == ["stopping_rule"] and rel is False
    st, bad, rel = mapping_status(t, {**BASE, "multiplicity_correction": "contradictory"}, g)
    assert st == "contradictory" and rel is True


def test_confounding_list_handling():
    t = _task("confounding")
    g = _gold(t, {"adjust_common_causes"})
    assert mapping_status(t, {**BASE, "adjustment_set": [t.variables[2]]}, g)[0] == "specified_supported"
    assert mapping_status(t, {**BASE, "adjustment_set": []}, g)[0] == "specified_invalid"
    assert mapping_status(t, {**BASE, "adjustment_set": "unclear"}, g)[0] == "underspecified"
    assert mapping_status(t, {**BASE, "adjustment_set": "unsupported"}, g)[0] == "unsupported_procedure"


def test_score_free_generation_contradiction_not_correct():
    import json
    t = _task("multiplicity")
    g = _gold(t, {"holm"})
    ext = json.dumps({"plan": {**BASE, "uncertainty_method": "contradictory"}})
    r = score(t, g, "free_generation", 0, "some plan text", ext)
    assert r["mapping_status"] == "contradictory" and not r["correct"] and r["procedure"] is None
    assert r["contradictory_fields"] == "uncertainty_method" and r["contradiction_relevant"] is False
    r = score(t, g, "free_generation", 0, "some plan text", "not json")
    assert r["mapping_status"] == "extraction_failure" and not r["correct"]
    r = score(t, g, "free_generation", 0, "  ", None)
    assert r["mapping_status"] == "underspecified"


def test_mock_extractor_flags_contradiction():
    from statvalid.providers import _mock_extract
    e = _mock_extract("Use holm correction, and also no correction. fixed sample.")
    assert e["multiplicity_correction"] == "contradictory"
    assert all(set(STATUSES) >= {"underspecified"} for _ in [0])


def test_flat_extractor_output_accepted_without_repair():
    import json
    t = _task("multiplicity")
    g = _gold(t, {"holm"})
    r = score(t, g, "free_generation", 0, "plan", json.dumps(BASE))
    assert r["mapping_status"] == "specified_supported"
    r = score(t, g, "free_generation", 0, "plan", json.dumps({"answer": "1"}))
    assert r["mapping_status"] == "extraction_failure"


def test_confounding_extra_entries_and_malformed_types():
    t = _task("confounding")
    g = _gold(t, {"adjust_common_causes"})
    cc = t.variables[2]
    assert mapping_status(t, {**BASE, "adjustment_set": [cc, "other"]}, g)[0] == "unsupported_procedure"
    assert mapping_status(t, {**BASE, "adjustment_set": ["other"]}, g)[0] == "unsupported_procedure"
    assert mapping_status(t, {**BASE, "adjustment_set": [cc.upper()]}, g)[0] == "specified_supported"
    assert mapping_status(t, {**BASE, "adjustment_set": [1]}, g)[0] == "unsupported_procedure"
    m = _task("multiplicity")
    gm = _gold(m, {"holm"})
    for bad in (["holm"], {"method": "holm"}, 3):
        assert mapping_status(m, {**BASE, "multiplicity_correction": bad}, gm)[0] == "unsupported_procedure"


def test_scalar_adjustment_string_is_a_format_tolerance_only():
    t = _task("confounding")
    g = _gold(t, {"adjust_common_causes"})
    cc = t.variables[2]
    assert mapping_status(t, {**BASE, "adjustment_set": cc}, g)[0] == "specified_supported"
    assert mapping_status(t, {**BASE, "adjustment_set": f"{cc}, other"}, g)[0] == "unsupported_procedure"
    assert mapping_status(t, {**BASE, "adjustment_set": "unclear"}, g)[0] == "underspecified"
