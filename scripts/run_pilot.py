"""Pilot runner. Usage: uv run python scripts/run_pilot.py --config configs/pilot/p1.yaml --max-calls 1760 [--dry-run] [--limit-tasks N]

Run ID p0-<date>-<config hash8>. Outputs: artifacts/tables/<run_id>.csv (scored rows, committed);
artifacts/runs/<run_id>/cache.jsonl (raw outputs, gitignored) and manifest.json.
"""
import argparse
import collections
import hashlib
import json
import subprocess
import time
from pathlib import Path

import pandas as pd
import yaml

from statvalid.procedures.registry import EVALUATOR_VERSION
from statvalid.providers.local import OllamaProvider
from statvalid.runner import run
from statvalid.generators.families import GENERATOR_VERSION

ROOT = Path(__file__).resolve().parents[1]
ap = argparse.ArgumentParser()
ap.add_argument("--config", default="configs/pilot/p0.yaml")
ap.add_argument("--limit-tasks", type=int)
ap.add_argument("--max-calls", type=int, required=True, help="hard cap on ALL attempts; may not exceed the config's budget.max_attempts")
ap.add_argument("--extractor", help="Ollama tag of a shared extractor (overrides the config; p0 default: each model extracts its own plan)")
ap.add_argument("--dry-run", action="store_true", help="verify config, hashes and installed digests; make no generation call")
a = ap.parse_args()
raw = (ROOT / a.config).read_bytes()
cfg = yaml.safe_load(raw)
name = cfg.get("name", "p0")
assert cfg.get("status") not in ("draft_not_frozen", "skeleton"), "config is a draft; freeze it before any call"
assert cfg["generator"] == GENERATOR_VERSION and cfg["evaluator"] == EVALUATOR_VERSION
if "prompt_sha256" in cfg:
    from statvalid.freeze import prompt_hash
    assert prompt_hash() == cfg["prompt_sha256"], "prompts changed since the config was frozen"
cap = cfg.get("budget", {}).get("max_attempts")
assert cap is None or a.max_calls <= cap, f"--max-calls {a.max_calls} exceeds the frozen cap {cap}"
if "manifest" in cfg["split"]:
    sp_path = ROOT / cfg["split"]["manifest"]
    assert hashlib.sha256(sp_path.read_bytes()).hexdigest() == cfg["split"]["sha256"], "split manifest changed"
    split = yaml.safe_load(sp_path.read_text(encoding="utf-8"))["split"]
else:
    split = None


def keep(tr):
    if split is None:
        return True
    mech = next(m for m in split if tr.family_id.startswith(m + "-"))
    dom = tr.family_id[len(mech) + 1:].split("-")[0]
    return split[mech][dom] == cfg["split"]["use"]


def tag_of(m):
    return m["tag"] if isinstance(m, dict) else m


def check_digest(p, m):
    if isinstance(m, dict) and m.get("digest"):
        assert p.meta["digest"].removeprefix("sha256:").startswith(m["digest"][:12]), f"{m['tag']}: installed digest differs from the frozen config"


from statvalid.freeze import run_id as make_run_id
run_id = make_run_id(name, raw)   # smoke runs share the ledger, so they count toward the cap
table_id = run_id + (f"-smoke{a.limit_tasks}" if a.limit_tasks else "")
rd = ROOT / "artifacts" / "runs" / run_id
if not a.dry_run:
    rd.mkdir(parents=True, exist_ok=True)
frames, models, t0 = [], [], time.time()
d = cfg["decoding"]
ex_cfg = cfg.get("extractor")
ex_tag = a.extractor or (ex_cfg["tag"] if isinstance(ex_cfg, dict) else None)
ext_p = OllamaProvider(ex_tag, temperature=d["temperature"], max_tokens=d["max_tokens"], seed=d["seed"], num_ctx=d["num_ctx"]) if ex_tag else None
if ext_p and isinstance(ex_cfg, dict) and ex_cfg.get("digest"):
    check_digest(ext_p, ex_cfg)
for m in cfg["models"]:
    tag = tag_of(m)
    p = OllamaProvider(tag, temperature=d["temperature"], max_tokens=d["max_tokens"], seed=d["seed"], num_ctx=d["num_ctx"])
    check_digest(p, m)
    if a.dry_run:
        print("ok", p.model_id)
        continue
    models.append(p.meta | {"model_id": p.model_id})
    k = keep if not a.limit_tasks else (lambda tr, c=collections.Counter(): keep(tr) and (c.update([tr.lineage_id.split("-")[0]]) or c[tr.lineage_id.split("-")[0]] <= a.limit_tasks))   # first N tasks PER mechanism
    frames.append(run(p, draws=cfg["gold_draws"], cache_path=rd / "cache.jsonl", keep=k, extractor=ext_p, max_calls=a.max_calls))
    print(tag, "done", round(time.time() - t0), "s", flush=True)
if a.dry_run:
    print(f"dry run ok: {run_id}; planned {cfg.get('budget', {}).get('planned_calls')} calls, cap {a.max_calls}; extractor {ex_tag}")
    raise SystemExit
df = pd.concat(frames, ignore_index=True)
df.to_csv(ROOT / "artifacts" / "tables" / f"{table_id}.csv", index=False)
commit = subprocess.run(["git", "rev-parse", "HEAD"], capture_output=True, text=True, cwd=ROOT).stdout.strip()
dirty = bool(subprocess.run(["git", "status", "--porcelain", "--", "src", "scripts", "configs"], capture_output=True, text=True, cwd=ROOT).stdout.strip())
(rd / "manifest.json").write_text(json.dumps({"run_id": run_id, "config_sha256": hashlib.sha256(raw).hexdigest(), "git_commit": commit,
                                              "code_dirty": dirty, "models": models, "extractor": ext_p.meta if ext_p else "same_model", "max_calls": a.max_calls,
                                              "prompt_sha256": cfg.get("prompt_sha256"), "rows": len(df),
                                              "calls": sum(1 for _ in (rd / "cache.jsonl").open()),
                                              "seconds": round(time.time() - t0, 1)}, indent=1))
print(run_id, len(df), "rows")
