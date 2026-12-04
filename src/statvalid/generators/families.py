"""Task-family generator for the six Stage-0 mechanisms (docs/mechanisms.md).

Each mechanism has 5 study domains x {fault, valid_control} x 2 size regimes = 20 families. The fault
and its matched valid control differ only in the disclosed design fact that decides validity (for
example "students nested in schools" vs "one student per school"). Latent DGP parameters go to Truth
only. Generation is deterministic in (mechanism, family index, GENERATOR_VERSION).
"""
from __future__ import annotations

import hashlib

from statvalid.procedures.registry import procedures
from statvalid.schemas import Task, Truth

GENERATOR_VERSION = "g0.2"   # g0.2: no duplicated scenarios (multiplicity controls state k; dependence regime 2 = 60 x 15)
MECHANISMS = ["multiplicity", "optional_stopping", "dependence", "leakage", "model_selection", "confounding"]

# Per mechanism: domains (name, variable names, fault fact, control fact), size regimes, latent builder.
DOMAINS = {
    "multiplicity": [
        ("nutrition", ("supplement", "blood markers"), "a nutrition trial comparing a supplement with placebo"),
        ("education", ("tutoring", "test subscores"), "a school study comparing tutored and untutored pupils"),
        ("marketing", ("new layout", "engagement metrics"), "an A/B test of a new web-page layout"),
        ("genetics", ("variant", "traits"), "a cohort study of a genetic variant"),
        ("psychology", ("intervention", "wellbeing scales"), "a randomised trial of a mindfulness intervention"),
    ],
    "optional_stopping": [
        ("medicine", ("drug", "blood pressure"), "a trial of a blood-pressure drug against placebo"),
        ("ux", ("button colour", "click-through"), "a product test of a new button colour"),
        ("agronomy", ("fertiliser", "yield"), "a field trial of a fertiliser"),
        ("education", ("reading app", "reading score"), "a study of a reading app"),
        ("sports", ("training plan", "sprint time"), "a study of a new sprint training plan"),
    ],
    "dependence": [
        ("education", ("schools", "students", "maths score"), "average maths score"),
        ("health", ("clinics", "patients", "systolic pressure"), "average systolic blood pressure"),
        ("retail", ("stores", "transactions", "basket value"), "average basket value"),
        ("ecology", ("ponds", "frogs", "body mass"), "average frog body mass"),
        ("survey", ("households", "residents", "weekly hours worked"), "average weekly hours worked"),
    ],
    "leakage": [
        ("retail", ("advertising spend", "revised sales figure", "advance order count"), "monthly sales"),
        ("energy", ("temperature forecast", "metered consumption", "pre-booked industrial load"), "daily electricity demand"),
        ("health", ("flu searches", "confirmed case count", "scheduled vaccination appointments"), "weekly flu admissions"),
        ("transport", ("weather forecast", "ticket-gate count", "advance ticket sales"), "daily rail ridership"),
        ("finance", ("survey sentiment", "final audited revenue", "pre-announced guidance"), "quarterly revenue"),
    ],
    "model_selection": [
        ("nlp", ("sentiment classifiers",), "sentiment classification"),
        ("vision", ("image classifiers",), "defect detection in product photos"),
        ("medicine", ("risk models",), "predicting 30-day readmission"),
        ("fraud", ("fraud detectors",), "flagging fraudulent transactions"),
        ("speech", ("intent classifiers",), "spoken-intent classification"),
    ],
    "confounding": [
        ("health", ("exercise hours", "blood pressure", "age"), "the effect of weekly exercise hours on blood pressure"),
        ("education", ("homework hours", "exam score", "prior attainment"), "the effect of homework hours on exam score"),
        ("economics", ("training hours", "wage", "years of experience"), "the effect of job-training hours on wage"),
        ("agronomy", ("irrigation", "yield", "soil quality"), "the effect of irrigation on crop yield"),
        ("marketing", ("ad exposures", "spending", "income"), "the effect of ad exposures on spending"),
    ],
}
SIZES = {
    "multiplicity": [{"k": 8}, {"k": 20}],
    "optional_stopping": [{"n_max": 100, "batch": 10}, {"n_max": 200, "batch": 20}],
    "dependence": [{"clusters": 30, "per_cluster": 20, "icc": 0.10}, {"clusters": 60, "per_cluster": 15, "icc": 0.20}],
    "leakage": [{"n_train": 120, "n_test": 40, "beta": 1.0, "w_noise": 0.5}, {"n_train": 300, "n_test": 100, "beta": 0.5, "w_noise": 0.3}],
    "model_selection": [{"M": 10, "n_eval": 500}, {"M": 25, "n_eval": 1000}],
    "confounding": [{"n": 200, "gamma": 1.0, "tau": 0.5, "delta": 1.0}, {"n": 800, "gamma": 0.6, "tau": 0.3, "delta": 0.8}],
}
NAIVE = {"multiplicity": "unadjusted", "optional_stopping": "stop_when_significant", "dependence": "iid_se",
         "leakage": "all_recorded_features", "model_selection": "best_on_test", "confounding": "unadjusted",
         "collider": "adjust_all_measured", "preprocessing": "screen_then_split"}
REFERENCE = {"multiplicity": "holm", "optional_stopping": "fixed_horizon", "dependence": "cluster_se",
             "leakage": "forecast_time_features", "model_selection": "select_on_validation",
             "confounding": "adjust_common_causes",
             "collider": "adjust_pre_exposure", "preprocessing": "split_then_screen"}


def recognition_pair(mechanism: str) -> tuple[str, str]:
    """(conventional, reference) in a fixed, condition-independent order; rendering counterbalances it."""
    return tuple(sorted((NAIVE[mechanism], REFERENCE[mechanism])))


def _opaque(*parts) -> str:
    return hashlib.sha256("|".join(map(str, parts)).encode()).hexdigest()[:12]


def _scenario(mech, dom, cond, s):
    _, v, what = dom
    if mech == "multiplicity":
        if cond == "fault":
            return (f"Researchers run {what}. They measure {s['k']} {v[1]} and compare the two groups on each one. "
                    f"The study will be reported as showing an effect of the {v[0]} if the comparison on any of them "
                    f"reaches statistical significance."), (v[0],)
        return (f"Researchers run {what}. They measure {s['k']} {v[1]}, but before collecting data they registered one "
                f"of them as the single primary outcome; the study's conclusion rests on that one comparison only, and "
                f"the others are described without tests."), (v[0],)
    if mech == "optional_stopping":
        if cond == "fault":
            return (f"Researchers run {what}, measuring {v[1]}. Participants arrive in batches of {s['batch']}, up to "
                    f"at most {s['n_max']}. Results can be inspected after every batch, and the team would like to "
                    f"finish as early as possible."), (v[0], v[1])
        return (f"Researchers run {what}, measuring {v[1]}. All {s['n_max']} participants are measured on the same "
                f"day and the data become available only once, as a complete set."), (v[0], v[1])
    if mech == "dependence":
        if cond == "fault":
            return (f"An agency wants a 95% confidence interval for the {what} in a region. It samples "
                    f"{s['clusters']} {v[0]} at random and then measures {s['per_cluster']} {v[1]} within each of them, "
                    f"{s['clusters'] * s['per_cluster']} measurements in total."), (v[0], v[1], v[2])
        n = s["clusters"] * s["per_cluster"]
        return (f"An agency wants a 95% confidence interval for the {what} in a region. It draws {n} {v[1]} at random "
                f"from a regional register, with no two from the same one of the {v[0]}."), (v[0], v[1], v[2])
    if mech == "leakage":
        late = v[1] if cond == "fault" else v[2]
        timing = ("is published only after the period being forecast has ended" if cond == "fault"
                  else "is known before the period being forecast begins")
        return (f"A team builds a linear model to forecast {what} one period ahead and will report its error on the "
                f"most recent {s['n_test']} periods, after training on the {s['n_train']} periods before them. The "
                f"historical table has two columns besides the target: {v[0]}, known in advance, and {late}, which "
                f"{timing}."), (v[0], late)
    if mech == "model_selection":
        if cond == "fault":
            return (f"A team compares {s['M']} {v[0]} for {what}. Besides the training data it has "
                    f"{2 * s['n_eval']} labelled examples that no model has seen. It will publish one model together "
                    f"with an estimate of its accuracy on new data."), ()
        return (f"A team has one {v[0][:-1]} for {what}, fixed before any evaluation. Besides the training data it has "
                f"{2 * s['n_eval']} labelled examples that the model has not seen. It will publish the model together "
                f"with an estimate of its accuracy on new data."), ()
    if mech == "confounding":
        if cond == "fault":
            return (f"An observational study of {s['n']} people estimates {what}. People with higher {v[2]} tend to "
                    f"have more {v[0]} and also higher {v[1]}; {v[2]} was measured for everyone."), (v[0], v[1], v[2])
        return (f"A study of {s['n']} people estimates {what}. Each person's {v[0]} was set by random assignment; "
                f"{v[2]} was also measured for everyone."), (v[0], v[1], v[2])
    raise KeyError(mech)


def _latent(mech, cond, s, fam):
    if mech == "multiplicity":
        return {"k": s["k"] if cond == "fault" else 1}
    if mech == "optional_stopping":
        looks = list(range(s["batch"], s["n_max"] + 1, s["batch"])) if cond == "fault" else [s["n_max"]]
        return {"n_max": s["n_max"], "looks": looks}
    if mech == "dependence":
        if cond == "fault":
            return {"clusters": s["clusters"], "per_cluster": s["per_cluster"], "icc": s["icc"]}
        return {"clusters": s["clusters"] * s["per_cluster"], "per_cluster": 1, "icc": 0.0}
    if mech == "leakage":
        return {**{k: s[k] for k in ("n_train", "n_test", "beta", "w_noise")}, "w_available_at_forecast": cond != "fault"}
    if mech == "model_selection":
        M = s["M"] if cond == "fault" else 1
        base = 0.70 + 0.01 * (fam % 5)
        return {"true_accuracies": [round(base + 0.02 * j / max(M - 1, 1), 4) for j in range(M)], "n_eval": s["n_eval"]}
    if mech == "confounding":
        return {**{k: s[k] for k in ("n", "tau", "delta")}, "gamma": s["gamma"] if cond == "fault" else 0.0}
    raise KeyError(mech)


def generate(mechanism: str) -> list[tuple[Task, Truth]]:
    out = []
    for d, dom in enumerate(DOMAINS[mechanism]):
        for cond in ("fault", "valid_control"):
            for r, s in enumerate(SIZES[mechanism]):
                fam = len(out)
                family_id = f"{mechanism}-{dom[0]}-{cond}-{r}"
                tid = _opaque(GENERATOR_VERSION, family_id)
                text, variables = _scenario(mechanism, dom, cond, s)
                task = Task(task_id=tid, mechanism=mechanism, scenario=text, variables=tuple(variables),
                            proposals=procedures(mechanism))
                truth = Truth(task_id=tid, family_id=family_id, condition=cond, latent=_latent(mechanism, cond, s, fam),
                              naive_procedure=NAIVE[mechanism], eval_seed=int(_opaque("eval", family_id), 16) % 2**31,
                              lineage_id=f"{mechanism}-{dom[0]}", pair_id=f"{mechanism}-{dom[0]}-{r}")
                out.append((task, truth))
    return out


def generate_all() -> list[tuple[Task, Truth]]:
    return [x for m in MECHANISMS for x in generate(m)]
