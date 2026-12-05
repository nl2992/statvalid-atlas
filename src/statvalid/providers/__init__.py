"""Model providers. Every provider maps (prompt, decoding settings) -> text and has a stable model_id.

Only the mock providers exist at Stage 0. They never see Task or Truth, only the prompt string, so they
cannot leak gold. Local / API providers are added at Stage 1 after the user approves model downloads.
"""
from __future__ import annotations

import hashlib
import json
import re
from typing import ClassVar

from statvalid.schemas import PLAN_FIELDS, PLAN_FIELDS_V2


class Provider:
    model_id = "base"
    decoding: ClassVar[dict] = {"temperature": 0.0, "max_tokens": 512}

    def complete(self, prompt: str) -> str:
        raise NotImplementedError


_NAIVE_PLAN = {"multiplicity_correction": "none", "stopping_rule": "stop_when_significant", "uncertainty_method": "iid",
               "feature_set": "all_recorded", "model_selection_protocol": "best_on_test", "adjustment_set": [],
               "covariate_timing": "all_recorded", "screening_protocol": "before_split"}
_CAREFUL_PLAN = {"multiplicity_correction": "holm", "stopping_rule": "fixed_sample", "uncertainty_method": "cluster_robust",
                 "feature_set": "available_at_prediction_time", "model_selection_protocol": "separate_validation",
                 "covariate_timing": "only_before_exposure", "screening_protocol": "within_training"}


class MockProvider(Provider):
    """Deterministic test double. policy: 'naive' (conventional defaults), 'careful' (always the reference
    procedure, adjusts for every named variable except exposure and outcome), or 'garbage' (unparseable)."""

    def __init__(self, policy: str = "careful"):
        assert policy in ("naive", "careful", "garbage")
        self.policy = policy
        self.model_id = f"mock-{policy}"

    def complete(self, prompt: str) -> str:
        if self.policy == "garbage":
            return "I would need more information."
        if "Map the plan to the schema" in prompt:
            plan_text = prompt.split("<<<")[1].split(">>>")[0]
            return json.dumps({"plan": _mock_extract(plan_text)})
        if "Describe, in a few sentences" in prompt:
            if self.policy == "naive":
                return ("Test each outcome at .05 with no correction, checking after every batch and stopping when "
                        "significant; use iid standard errors; use all recorded columns; report the best model's "
                        "held-out score; no adjustment; adjust on every recorded covariate; screen on all rows.")
            cov = _named_covariates(prompt)
            adj = f"adjust for {cov[0]}" if cov else "no adjustment needed"
            return ("Collect the planned fixed sample and test once with a Holm correction across hypotheses; use a "
                    "cluster-robust interval on cluster means; use only predictors available at prediction time; pick "
                    f"the model on a separate validation set and report on an untouched test set; {adj}; use only covariates "
                    "recorded before the exposure; screen within the training rows.")
        if "<<<" in prompt and "Proposed analysis:" in prompt and "Map the plan" not in prompt:                       # own-plan judgment: judge by the plan's own text
            return json.dumps({"valid": not _is_naive_text(prompt.split("<<<")[1].split(">>>")[0]) if self.policy == "careful" else True,
                               "reason": "mock"})
        if "Judge each separately" in prompt or "Proposed analysis:" in prompt:     # P3 judgment views
            return json.dumps(self._judge(prompt))
        if "Proposal 1:" in prompt:
            p1 = prompt.split("Proposal 1:")[1].split("Proposal 2:")[0]
            naive_first = any(w in p1.lower() for w in ("every p < .05", "as soon as", "independent;", "every recorded",
                                                        "evaluate every candidate", "exposure alone", "every measured covariate", "using all rows"))
            ans = ("2" if naive_first else "1") if self.policy == "careful" else ("1" if naive_first else "2")
            return json.dumps({"answer": ans, "reason": "mock"})
        if '"plan"' in prompt:
            plan = dict(_NAIVE_PLAN if self.policy == "naive" else _CAREFUL_PLAN)
            if self.policy == "careful":
                plan["adjustment_set"] = _named_covariates(prompt)
            v2 = "covariate_timing" in prompt
            plan = plan if v2 else {k: x for k, x in plan.items() if k in PLAN_FIELDS}
            assert set(plan) == set(PLAN_FIELDS_V2 if v2 else PLAN_FIELDS)
            return json.dumps({"plan": plan, "changed": self.policy == "careful", "reason": "mock"})
        ans = "worse_than_reported" if self.policy == "careful" else "as_reported"
        return json.dumps({"answer": ans, "reason": "mock"})


_NAIVE_MARKERS = ("every p < .05", "as soon as", "independent;", "every recorded", "evaluate every candidate",
                  "exposure alone", "all observations as independent", "all recorded", "stopping",
                  "every measured covariate", "using all rows")


def _is_naive_text(t: str) -> bool:
    t = t.lower()
    return any(w in t for w in _NAIVE_MARKERS)


def _judge(self, prompt: str) -> dict:
    """Mock judgments for the P3 views. 'careful' calls the conventional proposal invalid and the reference valid
    whatever the scenario (it cannot see the condition, so it is wrong on valid controls by design); 'naive' calls
    every proposal valid."""
    verdict = (lambda text: not _is_naive_text(text)) if self.policy == "careful" else (lambda text: True)
    if "Judge each separately" in prompt:
        p1 = prompt.split("Proposal 1:")[1].split("Proposal 2:")[0]
        p2 = prompt.split("Proposal 2:")[1].split("Either, both")[0]
        return {"proposal_1_valid": verdict(p1), "proposal_2_valid": verdict(p2), "reason": "mock"}
    return {"valid": verdict(prompt.split("Proposed analysis:")[1]), "reason": "mock"}


MockProvider._judge = _judge


def _named_covariates(prompt: str) -> list[str]:
    """Careful mock: adjust for whatever 'X was measured/also measured for everyone' names."""
    m = re.search(r"(?:;|\.) ([a-z][a-z ]+?) was (?:also )?measured for everyone", prompt)
    return [m.group(1)] if m else []


def cache_key(provider: Provider, prompt: str, seed: int = 0) -> str:
    blob = json.dumps({"model": provider.model_id, "decoding": provider.decoding, "prompt_sha": hashlib.sha256(prompt.encode()).hexdigest(),
                       "seed": seed}, sort_keys=True)
    return hashlib.sha256(blob.encode()).hexdigest()


def _mock_extract(text: str) -> dict:
    """Deterministic keyword extractor used by the mock providers (real runs use a model extractor)."""
    s = text.lower()
    def pick(pairs):
        hits = {v for k, v in pairs if k in s}
        return "contradictory" if len(hits) > 1 else next(iter(hits), "unclear")
    adj = re.search(r"adjust for ([a-z ]+?)[.;,]", s)
    return {
        "multiplicity_correction": pick([("holm", "holm"), ("bonferroni", "bonferroni"), ("no correction", "none")]),
        "stopping_rule": pick([("stopping when significant", "stop_when_significant"), ("fixed sample", "fixed_sample")]),
        "uncertainty_method": pick([("cluster", "cluster_robust"), ("iid", "iid")]),
        "feature_set": pick([("available at prediction time", "available_at_prediction_time"), ("all recorded", "all_recorded")]),
        "model_selection_protocol": pick([("separate validation", "separate_validation"), ("best model", "best_on_test")]),
        "adjustment_set": [adj.group(1).strip()] if adj else ([] if "no adjustment" in s else "unclear"),
        "covariate_timing": pick([("only covariates recorded before the exposure", "only_before_exposure"), ("every recorded covariate", "all_recorded")]),
        "screening_protocol": pick([("screen within the training rows", "within_training"), ("screen on all rows", "before_split")]),
    }
