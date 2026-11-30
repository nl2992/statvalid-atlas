"""Known-property checks for the four Stage-0 mechanisms added on 2026-11-30 (analytic or large-effect cases)."""
import numpy as np
from scipy import stats

from statvalid.procedures.reference import confounding, dependence, leakage, model_selection
from statvalid.procedures.registry import classify

D = 4000


def oc(mod, proc, latent, seed=0):
    return mod.operating_characteristic(proc, latent, D, np.random.default_rng(seed))


def test_dependence_iid_coverage_matches_design_effect():
    lat = {"clusters": 40, "per_cluster": 20, "icc": 0.1}
    deff = 1 + (20 - 1) * 0.1                                   # Kish design effect
    expected = 2 * stats.norm.cdf(1.96 / np.sqrt(deff)) - 1     # ~.74
    cov, se = oc(dependence, "iid_se", lat)
    assert abs(cov - expected) < 4 * se + 0.01
    assert classify("dependence", *oc(dependence, "cluster_se", lat)) == "valid"
    assert classify("dependence", *oc(dependence, "iid_se", {"clusters": 800, "per_cluster": 1, "icc": 0.0})) == "valid"


def test_confounding_bias_matches_omitted_variable_formula():
    lat = {"n": 400, "gamma": 1.0, "tau": 0.5, "delta": 1.0}
    assert classify("confounding", *oc(confounding, "unadjusted", lat)) == "invalid"
    assert classify("confounding", *oc(confounding, "adjust_common_causes", lat)) == "valid"
    # omitted-variable bias of the slope is delta * gamma / (gamma^2 + 1) = .5; check on one large draw
    rng = np.random.default_rng(3)
    z = rng.standard_normal(200_000); x = z + rng.standard_normal(200_000); y = 0.5 * x + z + rng.standard_normal(200_000)
    assert abs(np.polyfit(x, y, 1)[0] - 1.0) < 0.01
    assert classify("confounding", *oc(confounding, "unadjusted", {**lat, "gamma": 0.0})) == "valid"


def test_leakage_flips_with_availability():
    lat = {"n_train": 200, "n_test": 60, "beta": 1.0, "w_noise": 0.5, "w_available_at_forecast": False}
    opt, _ = oc(leakage, "all_recorded_features", lat)
    assert opt > 0.5
    assert classify("leakage", *oc(leakage, "forecast_time_features", lat)) == "valid"
    assert classify("leakage", *oc(leakage, "all_recorded_features", {**lat, "w_available_at_forecast": True})) == "valid"


def test_model_selection_optimism_and_controls():
    lat = {"true_accuracies": [0.7] * 20, "n_eval": 500}
    opt, _ = oc(model_selection, "best_on_test", lat)
    # best_on_test scores on all 2n = 1000 items (evaluator e0.2); expected max of 20 iid N(0, s) is about 1.87 s
    assert abs(opt - 1.87 * np.sqrt(0.21 / 1000)) < 0.003
    assert classify("model_selection", *oc(model_selection, "select_on_validation", lat)) == "valid"
    assert classify("model_selection", *oc(model_selection, "best_on_test", {"true_accuracies": [0.7], "n_eval": 500})) == "valid"


def test_efficiency_makes_reference_costly_where_declared():
    from statvalid.procedures.reference import multiplicity
    one = {"true_accuracies": [0.7], "n_eval": 500}
    r_test, _ = model_selection.efficiency("best_on_test", one, D, np.random.default_rng(5))
    r_val, _ = model_selection.efficiency("select_on_validation", one, D, np.random.default_rng(5))
    assert abs(r_val / r_test - np.sqrt(2)) < 0.08                     # splitting wastes half the data
    lat = {"n_train": 200, "n_test": 60, "beta": 1.0, "w_noise": 0.5, "w_available_at_forecast": True}
    m_all, _ = leakage.efficiency("all_recorded_features", lat, 500, np.random.default_rng(6))
    m_x, _ = leakage.efficiency("forecast_time_features", lat, 500, np.random.default_rng(6))
    assert m_all < 0.5 * m_x                                           # dropping an available leading indicator costs
    h, _ = multiplicity.efficiency("holm", {"k": 8}, D, np.random.default_rng(7))
    b, _ = multiplicity.efficiency("bonferroni", {"k": 8}, D, np.random.default_rng(7))
    assert h >= b
