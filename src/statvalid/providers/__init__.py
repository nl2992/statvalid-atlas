"""Model providers. Every provider maps (prompt, decoding settings) -> text and has a stable model_id.

Only the mock providers exist at Stage 0. They never see Task or Truth, only the prompt string, so they
cannot leak gold. Local / API providers are added at Stage 1 after the user approves model downloads.
"""
from __future__ import annotations

import hashlib
import json
import re
from typing import ClassVar

from statvalid.schemas import PLAN_FIELDS


class Provider:
    model_id = "base"
    decoding: ClassVar[dict] = {"temperature": 0.0, "max_tokens": 512}

    def complete(self, prompt: str) -> str:
        raise NotImplementedError


_NAIVE_PLAN = {"multiplicity_correction": "none", "stopping_rule": "stop_when_significant", "uncertainty_method": "iid",
               "feature_set": "all_recorded", "model_selection_protocol": "best_on_test", "adjustment_set": []}
_CAREFUL_PLAN = {"multiplicity_correction": "holm", "stopping_rule": "fixed_sample", "uncertainty_method": "cluster_robust",
                 "feature_set": "available_at_prediction_time", "model_selection_protocol": "separate_validation"}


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
        if "Proposal 1:" in prompt:
            p1 = prompt.split("Proposal 1:")[1].split("Proposal 2:")[0]
            naive_first = any(w in p1.lower() for w in ("every p < .05", "as soon as", "independent;", "every recorded",
                                                        "evaluate every candidate", "exposure alone"))
            ans = ("2" if naive_first else "1") if self.policy == "careful" else ("1" if naive_first else "2")
            return json.dumps({"answer": ans, "reason": "mock"})
        if '"plan"' in prompt:
            plan = dict(_NAIVE_PLAN if self.policy == "naive" else _CAREFUL_PLAN)
            if self.policy == "careful":
                plan["adjustment_set"] = _named_covariates(prompt)
            assert set(plan) == set(PLAN_FIELDS)
            return json.dumps({"plan": plan, "changed": self.policy == "careful", "reason": "mock"})
        ans = "worse_than_reported" if self.policy == "careful" else "as_reported"
        return json.dumps({"answer": ans, "reason": "mock"})


def _named_covariates(prompt: str) -> list[str]:
    """Careful mock: adjust for whatever 'X was measured/also measured for everyone' names."""
    m = re.search(r"(?:;|\.) ([a-z][a-z ]+?) was (?:also )?measured for everyone", prompt)
    return [m.group(1)] if m else []


def cache_key(provider: Provider, prompt: str, seed: int = 0) -> str:
    blob = json.dumps({"model": provider.model_id, "decoding": provider.decoding, "prompt_sha": hashlib.sha256(prompt.encode()).hexdigest(),
                       "seed": seed}, sort_keys=True)
    return hashlib.sha256(blob.encode()).hexdigest()
