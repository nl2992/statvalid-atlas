"""Freeze configs/pilot/p2.yaml for additional local models (same tasks, prompts, extractor, decoding as p1).
Usage: uv run python scripts/freeze_p2.py TAG   (one model per config: configs/pilot/p2-<slug>.yaml, run id p2-<slug>-<hash>)
Digests/quantisation come from the local Ollama inventory. Planned calls = 120 x 7 per model (extractor calls
included); hard cap = planned + 40 per model. Writes the config only; nothing is run. p1's two models are not repeated."""
import json
import sys
import urllib.request
from pathlib import Path

import yaml

from statvalid.freeze import prompt_hash

ROOT = Path(__file__).resolve().parents[1]
H = "http://127.0.0.1:11434"


def get(path, body=None):
    req = urllib.request.Request(H + path, data=json.dumps(body).encode() if body else None, headers={"Content-Type": "application/json"})
    return json.loads(urllib.request.urlopen(req, timeout=60).read())


tags = sys.argv[1:]
assert len(tags) == 1, "one tag per config"
slug = tags[0].replace(":", "_").replace("/", "_")
inv = {m["name"]: m for m in get("/api/tags")["models"]}
p1 = yaml.safe_load((ROOT / "configs/pilot/p1.yaml").read_text(encoding="utf-8"))
models = []
for t in tags:
    assert t in inv, f"{t} not installed"
    q = get("/api/show", {"model": t}).get("details", {}).get("quantization_level")
    models.append({"tag": t, "digest": inv[t]["digest"], "quantization": q})
n = len(models)
cfg = {k: p1[k] for k in ("generator", "evaluator", "split", "tasks", "calls_per_task_model", "prompt_sha256", "extractor", "decoding", "gold_draws", "gates", "analysis", "unit_notes")}
cfg = {"name": f"p2-{slug}", "note": "Additional local models; identical protocol to p1 (frozen before any p2 call). Exploratory only.", **cfg}
assert cfg["prompt_sha256"] == prompt_hash(), "prompts changed since p1 was frozen"
cfg["models"] = models
planned = 120 * 7 * n
cfg["budget"] = {"planned_calls": planned, "max_attempts": planned + 40, "semantic_retries": False,
                 "retry_policy": "predeclared transport errors only; failed attempts stay in the ledger"}
out = ROOT / f"configs/pilot/p2-{slug}.yaml"
out.write_text(yaml.safe_dump(cfg, sort_keys=False), encoding="utf-8")
print(out, "planned", planned, "cap", planned + 40)
