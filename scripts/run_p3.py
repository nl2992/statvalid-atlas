"""P3 runner. Usage: python scripts/run_p3.py --config configs/pilot/p3-<model>.yaml --max-calls 520 [--dry-run] [--limit-tasks N]
Refuses non-frozen configs; re-checks the P3 prompt hash and task digest, installed digests and the attempt cap.
Outputs artifacts/tables/<run_id>.csv (scored rows), artifacts/runs/<run_id>/cache.jsonl (ledger) and manifest.json."""
import argparse
import hashlib
import json
import subprocess
import time
from pathlib import Path

import pandas as pd
import yaml

from statvalid.freeze import p3_prompt_hash, p3_task_digest, p3_tasks, run_id as make_run_id
from statvalid.providers.local import OllamaProvider
from statvalid.runner import run

ROOT = Path(__file__).resolve().parents[1]
ap = argparse.ArgumentParser()
ap.add_argument("--config", required=True)
ap.add_argument("--max-calls", type=int, required=True)
ap.add_argument("--dry-run", action="store_true")
ap.add_argument("--limit-tasks", type=int, help="smoke: first N tasks only (shares the ledger, counts toward the cap)")
a = ap.parse_args()
raw = (ROOT / a.config).read_bytes()
cfg = yaml.safe_load(raw)
assert cfg.get("status") == "frozen", "config is not frozen"
assert cfg["plan_schema"] == "v2" and cfg["evaluator"] == "e0.3"
assert p3_prompt_hash() == cfg["prompt_sha256"], "P3 prompts changed since the freeze"
assert p3_task_digest() == cfg["task_digest"], "P3 task set changed since the freeze"
cap = cfg["budget"]["max_attempts"]
assert a.max_calls <= cap, f"--max-calls {a.max_calls} exceeds the frozen cap {cap}"
d = cfg["decoding"]
run_id = make_run_id(cfg["name"], raw)
table_id = run_id + (f"-smoke{a.limit_tasks}" if a.limit_tasks else "")


def provider(tag):
    return OllamaProvider(tag, temperature=d["temperature"], max_tokens=d["max_tokens"], seed=d["seed"], num_ctx=d["num_ctx"])


def check(p, m):
    assert p.meta["digest"].removeprefix("sha256:").startswith(m["digest"][:12]), f"{m['tag']}: installed digest differs from the frozen config"


m = cfg["models"][0]
p, ext = provider(m["tag"]), provider(cfg["extractor"]["tag"])
check(p, m)
check(ext, cfg["extractor"])
if a.dry_run:
    print(f"dry run ok: {run_id}; planned {cfg['budget']['planned_calls']}, cap {a.max_calls}; model {p.model_id}; extractor {ext.model_id}")
    raise SystemExit
rd = ROOT / "artifacts" / "runs" / run_id
rd.mkdir(parents=True, exist_ok=True)
pairs = p3_tasks()
if a.limit_tasks:
    pairs = pairs[: a.limit_tasks]
t0 = time.time()
df = run(p, draws=cfg["gold_draws"], cache_path=rd / "cache.jsonl", extractor=ext, max_calls=a.max_calls, pairs=pairs,
         views=cfg["views"], evaluator_version=cfg["evaluator"], plan_schema=cfg["plan_schema"])
df.to_csv(ROOT / "artifacts" / "tables" / f"{table_id}.csv", index=False)
commit = subprocess.run(["git", "rev-parse", "HEAD"], capture_output=True, text=True, cwd=ROOT).stdout.strip()
dirty = bool(subprocess.run(["git", "status", "--porcelain", "--", "src", "scripts", "configs"], capture_output=True, text=True, cwd=ROOT).stdout.strip())
(rd / "manifest.json").write_text(json.dumps({"run_id": run_id, "config_sha256": hashlib.sha256(raw).hexdigest(), "git_commit": commit,
                                              "code_dirty": dirty, "model": p.meta | {"model_id": p.model_id},
                                              "extractor": ext.meta | {"model_id": ext.model_id}, "max_calls": a.max_calls,
                                              "prompt_sha256": cfg["prompt_sha256"], "task_digest": cfg["task_digest"],
                                              "rows": len(df), "calls": sum(1 for _ in (rd / "cache.jsonl").open()),
                                              "seconds": round(time.time() - t0, 1)}, indent=1))
print(run_id, len(df), "rows")
