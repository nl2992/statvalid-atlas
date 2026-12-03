"""Run p2 one model at a time, as each wanted model becomes fully installed (Ollama lists a tag only when complete).
Usage: uv run python scripts/await_models.py TAG [TAG ...] [--max-hours 24]
For each tag: freeze configs/pilot/p2-<slug>.yaml (scripts/freeze_p2.py) then run it under its own hard cap
(planned 840 + 40). Skips tags already run. One loaded model at a time; needs p1 finished."""
import argparse
import json
import subprocess
import time
import urllib.request
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]
ap = argparse.ArgumentParser()
ap.add_argument("tags", nargs="+")
ap.add_argument("--max-hours", type=float, default=24)
a = ap.parse_args()
done, t0 = set(), time.time()


def gpu_free_mib():
    out = subprocess.run(["nvidia-smi", "--query-gpu=memory.free", "--format=csv,noheader,nounits"], capture_output=True, text=True).stdout
    return int(out.split()[0])


def preflight(tag):
    """One real call: must return non-empty text (a thinking model that burns its cap returns nothing). Counts as no scored attempt."""
    code = ("from statvalid.providers.local import OllamaProvider as P;p=P(%r,max_tokens=32);r=p.complete('Reply with the single word: ok');"
            "import sys;print(repr(r),p.last);sys.exit(0 if r.strip() else 1)" % tag)
    return subprocess.run(["uv", "run", "python", "-c", code], cwd=ROOT, timeout=900).returncode == 0

while len(done) < len(a.tags) and time.time() - t0 < a.max_hours * 3600:
    inv = {m["name"]: m for m in json.loads(urllib.request.urlopen("http://127.0.0.1:11434/api/tags", timeout=30).read())["models"]}
    ready = [t for t in a.tags if t in inv and t not in done and inv[t]["size"] <= 6.5e9]
    print(time.strftime("%H:%M"), "ready:", ready, "done:", sorted(done), flush=True)
    if ready and gpu_free_mib() < 5500:
        print("GPU busy (another job); waiting", flush=True)
    elif ready and (ROOT / "artifacts/tables/p1-1299132d.csv").exists():
        t = ready[0]
        if not preflight(t):
            print(t, "preflight failed (empty output or error); skipping this model", flush=True)
            done.add(t)
            continue
        subprocess.run(["uv", "run", "python", "scripts/freeze_p2.py", t], cwd=ROOT, check=True)
        slug = t.replace(":", "_").replace("/", "_")
        cfgp = f"configs/pilot/p2-{slug}.yaml"
        cap = yaml.safe_load((ROOT / cfgp).read_text(encoding="utf-8"))["budget"]["max_attempts"]
        for i in range(3):      # resume after transport errors; every attempt counts toward the cap
            if subprocess.run(["uv", "run", "python", "scripts/run_pilot.py", "--config", cfgp, "--max-calls", str(cap)], cwd=ROOT).returncode == 0:
                done.add(t)
                break
        else:
            raise SystemExit(f"{t}: failed 3 times; stopping (see ledger)")
        continue
    time.sleep(120)
