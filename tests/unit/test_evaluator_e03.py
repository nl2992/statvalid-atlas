import numpy as np

from statvalid.procedures.registry import EVALUATOR_VERSION, evaluate

CTRL = {"n_train": 120, "n_test": 40, "beta": 1.0, "w_noise": 0.5, "w_available_at_forecast": True}
FAULT = {**CTRL, "w_available_at_forecast": False}


def test_default_version_is_unchanged_e02():
    assert EVALUATOR_VERSION == "e0.2"
    a = evaluate("leakage", "forecast_time_features", CTRL, 400, 7)
    b = evaluate("leakage", "forecast_time_features", CTRL, 400, 7, version="e0.2")
    assert a == b


def test_e03_uses_w_when_available_so_reference_is_not_penalised():
    e02 = evaluate("leakage", "forecast_time_features", CTRL, 600, 7)
    e03 = evaluate("leakage", "forecast_time_features", CTRL, 600, 7, version="e0.3")
    allr = evaluate("leakage", "all_recorded_features", CTRL, 600, 7, version="e0.3")
    assert e03["eff"] < 0.9 * e02["eff"]                     # w is a strong leading indicator: much lower prospective MSE
    assert abs(e03["eff"] - allr["eff"]) < 1e-9              # identical column set when w is available
    assert e03["verdict"] == "valid"


def test_e03_changes_nothing_when_w_unavailable():
    for proc in ("forecast_time_features", "all_recorded_features"):
        assert evaluate("leakage", proc, FAULT, 400, 3) == evaluate("leakage", proc, FAULT, 400, 3, version="e0.3")


def test_other_mechanisms_ignore_version():
    lat = {"k": 8}
    assert evaluate("multiplicity", "holm", lat, 300, 1) == evaluate("multiplicity", "holm", lat, 300, 1, version="e0.3")
