import numpy as np

from statvalid.procedures.reference.multiplicity import (
    fwer_unadjusted_exact,
    reject_bonferroni,
    reject_holm,
    reject_unadjusted,
    simulate_fwer,
)
from statvalid.procedures.reference.optional_stopping import type1_fixed_horizon, type1_peeking
from statvalid.statistics import classify_rate, mc_se

ALPHA, DRAWS = 0.05, 20_000


def test_mc_se_matches_spec():
    assert abs(mc_se(0.05, 10_000) - 0.00218) < 1e-5


def test_unadjusted_fwer_matches_analytic():
    rng = np.random.default_rng(0)
    for k in (1, 5, 20):
        emp = simulate_fwer(reject_unadjusted, k, ALPHA, DRAWS, rng)
        exact = fwer_unadjusted_exact(k, ALPHA)
        assert abs(emp - exact) < 4 * mc_se(exact, DRAWS)


def test_holm_and_bonferroni_control_fwer():
    rng = np.random.default_rng(1)
    for proc in (reject_bonferroni, reject_holm):
        rate = simulate_fwer(proc, 20, ALPHA, DRAWS, rng)
        assert classify_rate(rate, DRAWS, ALPHA, tol=0.02) == "valid"
    assert classify_rate(simulate_fwer(reject_unadjusted, 20, ALPHA, DRAWS, rng), DRAWS, ALPHA, 0.02) == "invalid"


def test_holm_dominates_bonferroni_and_matches_known_case():
    p = np.array([[0.01, 0.02, 0.04]])
    # Holm thresholds .05/3, .05/2, .05: 0.01 and 0.02 are rejected, then 0.04 <= 0.05 is rejected too.
    assert reject_holm(p, ALPHA).tolist() == [[True, True, True]]
    assert reject_bonferroni(p, ALPHA).tolist() == [[True, False, False]]
    p = np.array([[0.04, 0.01, 0.03]])  # 0.01 passes and 0.03 > .025 fails, so only 0.01 is rejected
    assert reject_holm(p, ALPHA).tolist() == [[False, True, False]]


def test_optional_stopping_inflates_type1_error():
    rng = np.random.default_rng(2)
    fixed = type1_fixed_horizon(DRAWS, 100, ALPHA, rng)
    peek = type1_peeking(DRAWS, 100, ALPHA, np.arange(10, 101, 10), rng)
    assert classify_rate(fixed, DRAWS, ALPHA, 0.02) == "valid"
    assert classify_rate(peek, DRAWS, ALPHA, 0.02) == "invalid"  # ~0.19 with 10 looks
    assert peek > 0.15
