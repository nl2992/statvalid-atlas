"""Frozen task, plan and verdict types.

A Task holds only what a model may see. Truth holds evaluator-only facts and must never be rendered
into a prompt, ID, filename or format choice (tests/leakage enforces this).
"""
from __future__ import annotations

from dataclasses import dataclass, field

# The typed analysis plan every generation / repair answer must fill. The same schema is used for every
# mechanism, so asking for it does not hint at which assumption is at stake.
PLAN_FIELDS = {
    "multiplicity_correction": ["none", "holm", "bonferroni"],
    "stopping_rule": ["fixed_sample", "stop_when_significant"],
    "uncertainty_method": ["iid", "cluster_robust"],
    "feature_set": ["all_recorded", "available_at_prediction_time"],
    "model_selection_protocol": ["best_on_test", "separate_validation"],
    "adjustment_set": "list of variable names to adjust for (may be empty)",
}

# Plan schema v2 (P3): the six fields above plus one per registry-v2 mechanism, used for every P3 task so the extra
# fields do not single out the v2 mechanisms. v1 is unchanged (frozen p1/p2 prompts).
PLAN_FIELDS_V2 = {**PLAN_FIELDS,
                  "covariate_timing": ["only_before_exposure", "all_recorded"],
                  "screening_protocol": ["before_split", "within_training"]}


@dataclass(frozen=True)
class Task:
    task_id: str                  # opaque hash; encodes nothing about mechanism, condition or truth
    mechanism: str                # used by the scorer, never rendered
    scenario: str                 # natural-language study description (disclosed facts only)
    variables: tuple[str, ...]    # variable names mentioned in the scenario
    proposals: dict[str, str]     # registry id -> plain-language proposal text (for recognition / repair)


@dataclass(frozen=True)
class Truth:
    task_id: str
    family_id: str
    condition: str                # "fault" or "valid_control"
    latent: dict = field(hash=False)   # DGP parameters for the evaluator
    naive_procedure: str          # the conventional-default registry id (invalid under "fault")
    eval_seed: int                # evaluator draw seed (common random numbers across methods)
    lineage_id: str = ""          # mechanism-domain: the independent unit for splits and clustered inference
    pair_id: str = ""             # lineage + size regime: matches a fault with its valid control


@dataclass(frozen=True)
class Gold:
    task_id: str
    verdicts: dict = field(hash=False)  # registry id -> {"value", "se", "verdict", optional "eff", "eff_se"}
    efficient: frozenset = frozenset()  # valid procedures within tolerance of the most efficient valid one

    @property
    def valid(self) -> set[str]:
        return {p for p, v in self.verdicts.items() if v["verdict"] == "valid"}

    @property
    def resolvable(self) -> bool:
        return bool(self.valid) and all(v["verdict"] != "ambiguous" for v in self.verdicts.values())
