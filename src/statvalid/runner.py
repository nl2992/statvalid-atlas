"""End-to-end pipeline: generate -> gold -> render -> provider -> parse -> score (one call per task x view x variant).

Gold is computed by the evaluator before any model call and never passed to the provider.
"""
from __future__ import annotations

import json
import hashlib
import time
from pathlib import Path

import pandas as pd

from statvalid.generators.families import generate, generate_all
from statvalid.procedures.registry import efficient_set, evaluate
from statvalid.providers import Provider, cache_key
from statvalid.rendering import EXTRACTION_PROMPT_VERSION, OWN_VIEW, VIEWS, render, render_extraction, render_own_plan
from statvalid.schemas import Gold
from statvalid.scoring import score, score_own_plan


def gold_for(task, truth, draws: int, version: str | None = None) -> Gold:
    kw = {"version": version} if version else {}
    v = {p: evaluate(task.mechanism, p, truth.latent, draws, truth.eval_seed, **kw) for p in task.proposals}
    return Gold(task.task_id, v, frozenset(efficient_set(task.mechanism, v)))


TWO_VARIANT_VIEWS = ("recognition", "recognition_either", "judge_proposal")


class CallCapExceeded(RuntimeError):
    pass


def run(provider: Provider, draws: int = 2000, mechanisms=None, cache_path: Path | None = None,
        extractor: Provider | None = None, keep=None, max_calls: int | None = None,
        pairs=None, views=None, evaluator_version: str | None = None, plan_schema: str = "v1") -> pd.DataFrame:
    """One call per (task, view, variant); free_generation adds one logged extraction call (extractor defaults to
    the provider itself; its model ID is recorded in every row).

    cache_path is an append-only ledger, flushed after every attempt. Each line has status "ok" or "error";
    only "ok" lines serve as cache. max_calls caps ALL attempts (ok + error, including lines from earlier
    runs on the same ledger); the call that would exceed it raises CallCapExceeded before reaching the
    provider. There are no semantic retries: a transport error is logged and re-raised."""
    extractor = extractor or provider
    if pairs is None:                          # default: the frozen g0.2 set; P3 passes its own pairs and views
        pairs = [x for m in mechanisms for x in generate(m)] if mechanisms else generate_all()
    views = views or VIEWS
    if keep is not None:                       # e.g. a split filter on Truth (evaluator side; never rendered)
        pairs = [(t, tr) for t, tr in pairs if keep(tr)]
    cache, attempts = {}, 0
    if cache_path and cache_path.exists():
        for line in cache_path.read_text(encoding="utf-8").splitlines():
            r = json.loads(line)
            attempts += 1
            if r.get("status", "ok") == "ok":
                cache[r["key"]] = r["text"]
    rows = []

    def log(rec):
        if cache_path:
            cache_path.parent.mkdir(parents=True, exist_ok=True)
            with cache_path.open("a", encoding="utf-8") as f:
                f.write(json.dumps(rec) + "\n")
                f.flush()

    def call(prov, prompt):
        nonlocal attempts
        key = cache_key(prov, prompt)
        if key not in cache:
            if max_calls is not None and attempts >= max_calls:
                raise CallCapExceeded(f"attempt cap {max_calls} reached")
            attempts += 1
            rec = {"key": key, "model": prov.model_id, "decoding": prov.decoding, "ts": time.time(),
                   "prompt_sha": hashlib.sha256(prompt.encode()).hexdigest()}
            try:
                text = prov.complete(prompt)
            except Exception as e:
                log({**rec, "status": "error", "error": repr(e)})
                raise
            cache[key] = text
            log({**rec, "status": "ok", "text": text})
        return cache[key]

    for task, truth in pairs:
        gold = gold_for(task, truth, draws, evaluator_version)
        gen_text = gen_row = None
        for view in views:
            if view == OWN_VIEW:
                continue                       # handled after free_generation, whose text it needs
            for variant in ((0, 1) if view in TWO_VARIANT_VIEWS else (0,)):
                text = call(provider, render(task, view, variant, plan_schema))
                ext = call(extractor, render_extraction(task, text, plan_schema)) if view == "free_generation" else None
                r = score(task, gold, view, variant, text, ext)
                rows.append({**r, "mechanism": task.mechanism, "condition": truth.condition, "family_id": truth.family_id,
                             "lineage_id": truth.lineage_id, "pair_id": truth.pair_id,
                             "model": provider.model_id, "extractor": extractor.model_id if ext is not None else None,
                             "extraction_prompt": EXTRACTION_PROMPT_VERSION if ext is not None else None,
                             "gold_resolvable": gold.resolvable})
                if view == "free_generation":
                    gen_text, gen_row = text, r
        if OWN_VIEW in views:
            assert gen_row is not None, "judge_own_plan needs free_generation in the same run"
            otext = call(provider, render_own_plan(task, gen_text))
            rows.append({**score_own_plan(otext, gen_row), "mechanism": task.mechanism, "condition": truth.condition,
                         "family_id": truth.family_id, "lineage_id": truth.lineage_id, "pair_id": truth.pair_id,
                         "model": provider.model_id, "extractor": None, "extraction_prompt": None,
                         "gold_resolvable": gold.resolvable})
    return pd.DataFrame(rows)
