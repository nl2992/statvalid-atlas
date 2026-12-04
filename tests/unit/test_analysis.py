import pandas as pd

from statvalid.analysis import paired_table, summarise
from statvalid.providers import MockProvider
from statvalid.runner import run


def _rows(policy):
    df = run(MockProvider(policy), draws=300)
    return df.assign(model=f"mock-{policy}")


def test_four_cells_partition_and_delta_identity():
    df = pd.concat([_rows("careful"), _rows("naive")], ignore_index=True)
    t = paired_table(df)
    assert (t[["both", "discrepancy", "reverse", "neither"]].sum(axis=1) == 1).all()
    assert ((t.R - t.G) == t.delta).all() and (t.delta_at_G_hi <= t.delta + 1e-12).all()
    assert t.model.nunique() == 2 and t.lineage_id.nunique() <= 30


def test_summary_runs_and_ci_brackets_estimate():
    df = pd.concat([_rows("careful"), _rows("naive")], ignore_index=True)
    s = summarise(df, B=300)
    for m, v in s["estimates"].items():
        assert v["ci95"][0] - 1e-9 <= v["estimate"] <= v["ci95"][1] + 1e-9, m
    assert s == summarise(df, B=300)                      # deterministic given the seed
    assert s["n_lineages"] <= 30 and sum(s["four_cell_counts"].values()) == s["n_tasks"]


def test_unresolvable_excluded_by_default():
    df = _rows("careful")
    n_all = len(paired_table(df, include_unresolvable=True))
    assert len(paired_table(df)) <= n_all
    assert len(paired_table(df)) == df[(df.view == "free_generation") & df.gold_resolvable].shape[0]


def test_careful_mock_has_no_gap_on_faults():
    # the mock never answers "both", so it fails recognition on controls by construction; faults are the clean check
    s = summarise(_rows("careful"), B=200)
    assert abs(s["by_condition"]["fault"]["delta"]) < 1e-9 and s["by_condition"]["fault"]["R"] == 1.0
    assert s["by_condition"]["valid_control"]["R"] == 0.0


def test_baselines_from_gold_table():
    from statvalid.analysis import baselines
    b = baselines("artifacts/tables/gold-g0.2-e0.2-2000.csv")
    assert b["reference"] == {"fault": 1.0, "valid_control": 1.0} and b["conventional"]["fault"] == 0.0


def test_fault_only_has_bootstrap_ci_containing_the_estimate():
    s = summarise(_rows("careful"), B=200)
    f = s["fault_only"]
    lo, hi = f["ci95"]["delta"]
    assert lo <= f["macro_over_model_mechanism"]["delta"] <= hi
