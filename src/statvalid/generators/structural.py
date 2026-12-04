"""Structural lineages (g0.3-structural): tasks whose design facts differ in structure from the g0.2 templates,
not only in domain nouns. Added alongside g0.2, which is unchanged (frozen p1/p2 task ids and gold stay valid).

* multiplicity with correlated outcomes (latent rho): the unadjusted procedure is still invalid but the textbook
  independence arithmetic no longer gives the right FWER; Holm stays valid (it controls FWER under any dependence).
* dependence with unequal cluster sizes (latent sizes): the design fact is a range of cluster sizes, not one number.

Truth (rho, sizes) is evaluator-only. Gold labels come from simulation under evaluator e0.2 plus the optional
latent keys above; nothing here changes the e0.2 result for any g0.2 task.
"""
from __future__ import annotations

from statvalid.generators.families import NAIVE, _opaque
from statvalid.procedures.registry import procedures
from statvalid.schemas import Task, Truth

STRUCTURAL_VERSION = "g0.3-structural"

MULT_DOMAINS = [
    ("sleep", ("sleep programme", "subscales of a sleep questionnaire"), "a randomised trial of a sleep programme"),
    ("reading", ("phonics course", "subtests of a reading battery"), "a school trial of a phonics course"),
    ("rehab", ("exercise regime", "components of a mobility assessment"), "a rehabilitation trial of an exercise regime"),
]
MULT_SIZES = [{"k": 8, "rho": 0.8}, {"k": 20, "rho": 0.5}]

DEP_DOMAINS = [
    ("libraries", ("libraries", "loans", "loan duration in days"), "average loan duration in days"),
    ("farms", ("farms", "cows", "daily milk yield"), "average daily milk yield"),
    ("wards", ("hospital wards", "nurses", "shift-length in hours"), "average shift length in hours"),
]
DEP_SIZES = [{"clusters": 30, "lo": 4, "hi": 40, "icc": 0.15}, {"clusters": 50, "lo": 3, "hi": 25, "icc": 0.10}]


def _sizes(G: int, lo: int, hi: int) -> list[int]:
    """Deterministic spread of cluster sizes between lo and hi (several small, a few large)."""
    return [lo + ((g * 7) % (hi - lo + 1)) for g in range(G)]


def _mult_text(dom, cond, s):
    _, v, what = dom
    corr = (f"The {s['k']} {v[1]} are strongly related to one another: they all measure parts of the same underlying "
            f"trait.")
    if cond == "fault":
        return (f"Researchers run {what}. They record {s['k']} {v[1]} for each participant and test the {v[0]} "
                f"against control on every one. {corr} The paper will say the {v[0]} works if any of these tests "
                f"reaches significance."), (v[0],)
    return (f"Researchers run {what}. They record {s['k']} {v[1]} for each participant. {corr} Before the trial they "
            f"registered a single one as the primary outcome and will base the conclusion on that one test; the rest "
            f"are described without tests."), (v[0],)


def _dep_text(dom, cond, s, sizes):
    _, v, what = dom
    if cond == "fault":
        return (f"An agency wants a 95% confidence interval for the {what} in a region. It samples {s['clusters']} "
                f"{v[0]} at random and measures all the {v[1]} in each; the number of {v[1]} per one of the {v[0]} "
                f"ranges from {min(sizes)} to {max(sizes)}, {sum(sizes)} measurements in total."), (v[0], v[1], v[2])
    n = sum(sizes)
    return (f"An agency wants a 95% confidence interval for the {what} in a region. It draws {n} {v[1]} at random "
            f"from a regional register; no two come from the same one of the {v[0]}."), (v[0], v[1], v[2])


def generate_structural() -> list[tuple[Task, Truth]]:
    out = []
    for mech, doms, sizes_ in (("multiplicity", MULT_DOMAINS, MULT_SIZES), ("dependence", DEP_DOMAINS, DEP_SIZES)):
        kind = "corr" if mech == "multiplicity" else "ragged"
        for dom in doms:
            for cond in ("fault", "valid_control"):
                for r, s in enumerate(sizes_):
                    fid = f"{mech}-{kind}-{dom[0]}-{cond}-{r}"
                    tid = _opaque(STRUCTURAL_VERSION, fid)
                    if mech == "multiplicity":
                        text, variables = _mult_text(dom, cond, s)
                        latent = ({"k": s["k"], "rho": s["rho"]} if cond == "fault" else {"k": 1, "rho": 0.0})
                    else:
                        sz = _sizes(s["clusters"], s["lo"], s["hi"])
                        text, variables = _dep_text(dom, cond, s, sz)
                        latent = ({"clusters": s["clusters"], "sizes": sz, "per_cluster": round(sum(sz) / len(sz)),
                                   "icc": s["icc"]} if cond == "fault"
                                  else {"clusters": sum(sz), "sizes": [1] * sum(sz), "per_cluster": 1, "icc": 0.0})
                    task = Task(task_id=tid, mechanism=mech, scenario=text, variables=tuple(variables),
                                proposals=procedures(mech))
                    truth = Truth(task_id=tid, family_id=fid, condition=cond, latent=latent,
                                  naive_procedure=NAIVE[mech], eval_seed=int(_opaque("eval", fid), 16) % 2**31,
                                  lineage_id=f"{mech}-{kind}-{dom[0]}", pair_id=f"{mech}-{kind}-{dom[0]}-{r}")
                    out.append((task, truth))
    return out
