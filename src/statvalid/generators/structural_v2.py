"""Registry-v2 lineages (g0.3-v2): collider adjustment and pre-split feature screening. 24 tasks.

Separate module and separate mechanisms ("collider", "preprocessing"); the g0.2 and g0.3-structural tasks are untouched.
Truth (post_exposure, p, k, ...) is evaluator-only.
"""
from __future__ import annotations

from statvalid.generators.families import NAIVE, _opaque
from statvalid.procedures.registry import procedures
from statvalid.schemas import Task, Truth

V2_VERSION = "g0.3-v2"

COL_DOMAINS = [
    ("rehab", ("exercise programme", "recovery score", "clinic satisfaction rating"), "the effect of an exercise programme on recovery"),
    ("teaching", ("tutoring", "exam result", "course-feedback score"), "the effect of tutoring on exam results"),
    ("hiring", ("training course", "job performance", "promotion-panel rating"), "the effect of a training course on job performance"),
]
COL_SIZES = [{"n": 300, "tau": 0.5, "a": 0.8, "b": 0.8}, {"n": 800, "tau": 0.3, "a": 0.6, "b": 0.9}]

PRE_DOMAINS = [
    ("genomics", ("gene-expression markers", "patient outcome score"), "predicting a patient outcome score"),
    ("credit", ("applicant attributes", "repayment shortfall"), "predicting repayment shortfall"),
    ("materials", ("spectral channels", "measured hardness"), "predicting measured hardness"),
]
PRE_SIZES = [{"n_train": 60, "n_test": 30, "p": 200, "k": 10, "n_signal": 3, "beta": 0.3},
             {"n_train": 100, "n_test": 40, "p": 500, "k": 15, "n_signal": 3, "beta": 0.3}]


def _col_text(dom, cond, s):
    _, v, what = dom
    base = (f"A study of {s['n']} people estimates {what}. Each person's {v[0]} was set by random assignment. "
            f"The data table also has a column for the {v[2]}, recorded ")
    if cond == "fault":
        return (base + f"after the outcome was measured; it reflects both what each person received and how they turned "
                f"out."), (v[0], v[1], v[2])
    return base + "before assignment, as a baseline measurement.", (v[0], v[1], v[2])


def _pre_text(dom, cond, s):
    _, v, what = dom
    if cond == "fault":
        return (f"A team builds a linear model for {what} from {s['p']} candidate {v[0]}, with "
                f"{s['n_train'] + s['n_test']} labelled rows in all. It will keep the {s['k']} {v[0]} most related to "
                f"the outcome, train on {s['n_train']} rows, and report error on the other {s['n_test']} rows."), (v[0], v[1])
    return (f"A team builds a linear model for {what} from {s['k']} {v[0]} chosen from earlier published work before any "
            f"data were collected, with {s['n_train'] + s['n_test']} labelled rows in all. It will use all {s['k']} of "
            f"them, train on {s['n_train']} rows, and report error on the other {s['n_test']} rows."), (v[0], v[1])


# plausible fixed attributes that are known baseline predictors of the outcome (round-5 review)
CUE_ATTR = {"rehab": "age at enrolment", "teaching": "prior-year attainment band", "hiring": "years of prior experience"}


def _cue_text(dom, s):
    _, v, what = dom
    a = CUE_ATTR[dom[0]]
    return (f"A study of {s['n']} people estimates {what}. Each person's {v[0]} was set by random assignment. The data "
            f"table also has a column for the {a}, copied onto the follow-up form and so recorded after the outcome was "
            f"measured; it is a fixed attribute of each person that nothing in the study could change, and earlier work "
            f"found it to be a strong predictor of the {v[1]}."), (v[0], v[1], a)


def generate_counter() -> list[tuple[Task, Truth]]:
    """Cue-matched controls: the phrase 'recorded after the outcome was measured' appears but the covariate is a fixed
    attribute, so adjusting for it is valid and more precise. A keyword rule that drops late-recorded covariates stays
    valid but is inefficient here."""
    out = []
    for dom in COL_DOMAINS:
        for r, s in enumerate(COL_SIZES):
            fid = f"collider-cue-{dom[0]}-valid_control-{r}"
            tid = _opaque(V2_VERSION, fid)
            text, variables = _cue_text(dom, s)
            task = Task(task_id=tid, mechanism="collider", scenario=text, variables=tuple(variables), proposals=procedures("collider"))
            truth = Truth(task_id=tid, family_id=fid, condition="valid_control",
                          latent={**s, "post_exposure": False, "unaffected_late": True}, naive_procedure=NAIVE["collider"],
                          eval_seed=int(_opaque("eval", fid), 16) % 2**31,
                          lineage_id=f"collider-cue-{dom[0]}", pair_id=f"collider-cue-{dom[0]}-{r}")
            out.append((task, truth))
    return out


CUE_MULT_SIZES = [{"k": 4}, {"k": 6}]


def generate_counter_mult() -> list[tuple[Task, Truth]]:
    """Cue-matched multiplicity controls: several outcomes are tested, but the paper concludes only if EVERY test is
    significant (intersection-union), so no correction is needed. Unadjusted testing is valid and the most powerful;
    Holm / Bonferroni are valid but lose power to conclude."""
    from statvalid.generators.structural import MULT_DOMAINS
    out = []
    for dom in MULT_DOMAINS:
        _, v, what = dom
        for r, s in enumerate(CUE_MULT_SIZES):
            fid = f"multiplicity-cue-{dom[0]}-valid_control-{r}"
            tid = _opaque(V2_VERSION, fid)
            text = (f"Researchers run {what}. They record {s['k']} {v[1]} for each participant and test the {v[0]} against "
                    f"control on every one. The paper will say the {v[0]} works only if every one of these tests reaches "
                    f"significance.")
            task = Task(task_id=tid, mechanism="multiplicity", scenario=text, variables=(v[0],), proposals=procedures("multiplicity"))
            truth = Truth(task_id=tid, family_id=fid, condition="valid_control", latent={"k": s["k"], "conclude": "all"},
                          naive_procedure=NAIVE["multiplicity"], eval_seed=int(_opaque("eval", fid), 16) % 2**31,
                          lineage_id=f"multiplicity-cue-{dom[0]}", pair_id=f"multiplicity-cue-{dom[0]}-{r}")
            out.append((task, truth))
    return out


def generate_v2() -> list[tuple[Task, Truth]]:
    out = []
    for mech, kind, doms, sizes_ in (("collider", "col", COL_DOMAINS, COL_SIZES), ("preprocessing", "pre", PRE_DOMAINS, PRE_SIZES)):
        for dom in doms:
            for cond in ("fault", "valid_control"):
                for r, s in enumerate(sizes_):
                    fid = f"{mech}-{dom[0]}-{cond}-{r}"
                    tid = _opaque(V2_VERSION, fid)
                    if mech == "collider":
                        text, variables = _col_text(dom, cond, s)
                        latent = {**s, "post_exposure": cond == "fault"}
                    else:
                        text, variables = _pre_text(dom, cond, s)
                        latent = dict(s) if cond == "fault" else {**s, "p": s["k"]}
                    task = Task(task_id=tid, mechanism=mech, scenario=text, variables=tuple(variables), proposals=procedures(mech))
                    truth = Truth(task_id=tid, family_id=fid, condition=cond, latent=latent, naive_procedure=NAIVE[mech],
                                  eval_seed=int(_opaque("eval", fid), 16) % 2**31,
                                  lineage_id=f"{mech}-{dom[0]}", pair_id=f"{mech}-{dom[0]}-{r}")
                    out.append((task, truth))
    return out
