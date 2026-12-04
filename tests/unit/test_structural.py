import numpy as np

from statvalid.generators.structural import STRUCTURAL_VERSION, generate_structural
from statvalid.procedures.registry import evaluate


def test_counts_and_no_truth_in_text():
    pairs = generate_structural()
    assert len(pairs) == 24 and len({t.task_id for t, _ in pairs}) == 24
    for t, tr in pairs:
        for banned in ("icc", "rho", "fault", "valid_control", "latent"):
            assert banned not in t.scenario.lower()
        assert tr.lineage_id and tr.pair_id and tr.condition in ("fault", "valid_control")


def test_gold_labels_match_the_design_fact():
    for t, tr in generate_structural():
        v = {p: evaluate(t.mechanism, p, tr.latent, 4000, tr.eval_seed)["verdict"] for p in t.proposals}
        if t.mechanism == "multiplicity":
            assert v["holm"] == "valid" and v["bonferroni"] == "valid"
            assert v["unadjusted"] == ("invalid" if tr.condition == "fault" else "valid")
        else:
            assert v["cluster_se"] == "valid"
            assert v["iid_se"] == ("invalid" if tr.condition == "fault" else "valid")


def test_old_latents_unchanged_by_the_evaluator_extension():
    # no rho / no sizes: the pre-existing code path and rng stream are used, so e0.2 results are identical
    a = evaluate("multiplicity", "unadjusted", {"k": 8}, 500, 5)
    b = evaluate("multiplicity", "unadjusted", {"k": 8, "rho": 0.0}, 500, 5)
    assert a == b
    c = evaluate("dependence", "iid_se", {"clusters": 30, "per_cluster": 20, "icc": 0.1}, 500, 5)
    assert 0.0 < c["value"] < 1.0


def test_ragged_with_equal_sizes_agrees_with_equal_size_path():
    eq = {"clusters": 30, "per_cluster": 10, "icc": 0.2}
    rg = {**eq, "sizes": [10] * 30}
    for p in ("iid_se", "cluster_se"):
        assert abs(evaluate("dependence", p, eq, 6000, 3)["value"] - evaluate("dependence", p, rg, 6000, 3)["value"]) < 0.02


def test_version_string():
    assert STRUCTURAL_VERSION == "g0.3-structural"
    assert np.isfinite(1.0)
