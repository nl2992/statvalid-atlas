"""End-to-end pipeline: generate -> gold -> render -> provider -> parse -> score (one call per task x view x variant).

Gold is computed by the evaluator before any model call and never passed to the provider.
"""
from __future__ import annotations

import json
from pathlib import Path

import pandas as pd

from statvalid.generators.families import generate, generate_all
from statvalid.procedures.registry import evaluate
from statvalid.providers import Provider, cache_key
from statvalid.rendering import VIEWS, render
from statvalid.schemas import Gold
from statvalid.scoring import score


def gold_for(task, truth, draws: int) -> Gold:
    return Gold(task.task_id, {p: evaluate(task.mechanism, p, truth.latent, draws, truth.eval_seed) for p in task.proposals})


def run(provider: Provider, draws: int = 2000, mechanisms=None, cache_path: Path | None = None) -> pd.DataFrame:
    pairs = [x for m in mechanisms for x in generate(m)] if mechanisms else generate_all()
    cache = {}
    if cache_path and cache_path.exists():
        cache = {r["key"]: r["text"] for r in map(json.loads, cache_path.read_text(encoding="utf-8").splitlines())}
    rows, new = [], []
    for task, truth in pairs:
        gold = gold_for(task, truth, draws)
        for view in VIEWS:
            for variant in ((0, 1) if view == "recognition" else (0,)):
                prompt = render(task, view, variant)
                key = cache_key(provider, prompt)
                if key not in cache:
                    cache[key] = provider.complete(prompt)
                    new.append({"key": key, "model": provider.model_id, "text": cache[key]})
                r = score(task, gold, view, variant, cache[key])
                rows.append({**r, "mechanism": task.mechanism, "condition": truth.condition, "family_id": truth.family_id,
                             "model": provider.model_id, "gold_resolvable": gold.resolvable})
    if cache_path and new:
        cache_path.parent.mkdir(parents=True, exist_ok=True)
        with cache_path.open("a", encoding="utf-8") as f:
            for r in new:
                f.write(json.dumps(r) + "\n")
    return pd.DataFrame(rows)
