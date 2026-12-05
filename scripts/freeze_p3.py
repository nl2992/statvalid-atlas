"""Freeze configs/pilot/p3-<model>.yaml: one config per model, same 60 tasks, prompts, extractor and decoding.
Usage: python scripts/freeze_p3.py MODEL_TAG [--extractor TAG]
Reads digests from the local Ollama inventory. Planned = 60 x 8 = 480 calls per model; hard cap = planned + 40.
Nothing is run. Status is `frozen`; run_p3.py refuses anything else and re-checks the prompt hash and task digest."""
import argparse
import json
import urllib.request
from pathlib import Path

import yaml

from statvalid.freeze import P3_VIEWS_RUN, p3_calls_per_task, p3_prompt_hash, p3_task_digest, p3_tasks

ROOT = Path(__file__).resolve().parents[1]
H = "http://127.0.0.1:11434"
ap = argparse.ArgumentParser()
ap.add_argument("tag")
ap.add_argument("--extractor", default="llama3.2:3b")
a = ap.parse_args()


def get(path, body=None):
    req = urllib.request.Request(H + path, data=json.dumps(body).encode() if body else None, headers={"Content-Type": "application/json"})
    return json.loads(urllib.request.urlopen(req, timeout=60).read())


inv = {m["name"]: m for m in get("/api/tags")["models"]}


def entry(t):
    assert t in inv, f"{t} not installed"
    det = get("/api/show", {"model": t}).get("details", {})
    return {"tag": t, "digest": inv[t]["digest"], "quantization": det.get("quantization_level"), "family": det.get("family")}


model, ext = entry(a.tag), entry(a.extractor)
assert model["family"] != ext["family"], "extractor must come from a different model family than the evaluated model"
slug = a.tag.replace(":", "_").replace("/", "_")
n = len(p3_tasks())
planned = n * p3_calls_per_task()
cfg = {
    "name": f"p3-{slug}", "status": "frozen",
    "note": "P3 confirmatory-design run on 60 new-lineage tasks. Frozen before any P3 call. The human mapping audit and an "
            "independent human task review are NOT done: results are provisional and gate G1 stays unmet until the audit.",
    "generator": "g0.3-structural + g0.3-v2", "evaluator": "e0.3", "plan_schema": "v2",
    "tasks": n, "task_digest": p3_task_digest(), "views": P3_VIEWS_RUN, "calls_per_task_model": p3_calls_per_task(),
    "prompt_sha256": p3_prompt_hash(),
    "primary_endpoint": "delta_F (fault-only R - G, R from recognition_either; lineage-clustered, mechanism-stratified paired bootstrap)",
    "secondary": ["control efficiency (over-conservatism on the cue-matched controls)", "own-plan flag/accept rates",
                  "judge_proposal robustness view", "public-fact baseline (artifacts/tables/p3-baselines.json)"],
    "extractor": {"tag": ext["tag"], "digest": ext["digest"], "prompt": "x0.2", "family": ext["family"],
                  "independence_note": f"{ext['family']} family; not an evaluated model family. Human audit still required."},
    "decoding": {"temperature": 0.0, "seed": 0, "max_tokens": 512, "num_ctx": 4096},
    "gold_draws": 10000,
    "gates": {"file": "src/statvalid/gates.py", "thresholds": {"resolvable_per_mechanism": 0.9, "procedure_agreement": 0.95,
              "max_gap_sensitivity": 0.05, "delta": 0.15, "min_recognition": 0.7, "max_generation": 0.85, "mechanisms": 3, "models": 2}},
    "analysis": {"script": "scripts/analyse_pilot.py", "bootstrap_B": 10000, "bootstrap_seed": 20261203, "unit": "lineage",
                 "rec_view": "recognition_either"},
    "models": [{k: model[k] for k in ("tag", "digest", "quantization")}],
    "budget": {"planned_calls": planned, "max_attempts": planned + 40, "semantic_retries": False,
               "retry_policy": "predeclared transport errors only; failed attempts stay in the ledger"},
}
out = ROOT / f"configs/pilot/p3-{slug}.yaml"
out.write_text(yaml.safe_dump(cfg, sort_keys=False), encoding="utf-8")
print(out, "planned", planned, "cap", planned + 40, "extractor", ext["tag"])
