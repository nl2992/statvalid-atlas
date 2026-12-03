import pandas as pd

from statvalid.gates import GATES, g0, g1, gate_report
from statvalid.analysis import summarise
from statvalid.providers import MockProvider
from statvalid.runner import run


def _rows():
    return pd.concat([run(MockProvider(p), draws=300).assign(model=f"mock-{p}") for p in ("careful", "naive")],
                     ignore_index=True)


def test_gate_report_structure_and_logic():
    rows = _rows()
    r = gate_report(rows, B=100)
    assert r["G1"]["verdict"] == "NOT_EVALUABLE"          # no audit supplied: never silently pass
    assert r["G2"]["verdict"] == "FAIL" and r["expand"].startswith("do not expand")   # mock: no recognition>generation gap
    assert set(r["G0"]["resolvable_per_mechanism"]) == set(rows.mechanism)


def test_g0_is_per_mechanism_not_pooled():
    rows = _rows()
    bad = rows[(rows.view == "free_generation") & (rows.mechanism == "leakage")].task_id.unique()[:10]
    rows.loc[rows.task_id.isin(bad), "gold_resolvable"] = False   # 10/20 unresolvable in one mechanism
    assert g0(rows)["verdict"] == "FAIL"


def test_g1_audit_agreement():
    rows = _rows()
    s = summarise(rows, B=100)
    f = rows[(rows.view == "free_generation")].head(40)
    ok = pd.DataFrame({"task_id": f.task_id, "model": f.model, "ann1": "holm", "ann2": "holm"})
    assert g1(rows, s, ok)["annotator_agreement"] == 1.0
    bad = ok.assign(ann2=["none"] * 20 + ["holm"] * 20)
    assert g1(rows, s, bad)["verdict"] == "FAIL"


def test_g1_requires_adjudicated_extractor_check():
    rows = _rows()
    s = summarise(rows, B=100)
    f = rows[rows.view == "free_generation"].head(40)
    ok = pd.DataFrame({"task_id": f.task_id, "model": f.model, "ann1": "holm", "ann2": "holm"})
    assert g1(rows, s, ok)["verdict"] == "NOT_EVALUABLE"
