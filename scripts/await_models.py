"""Wait for new Ollama downloads to finish, then freeze and run p2 on them (after p1 has finished).
Usage: uv run python scripts/await_models.py [--want 4] [--max-hours 12]
Considers installed tags other than p1's two, excludes embedding models and anything over 6.5 GB (8 GB GPU), and
needs no *-partial blobs in the Ollama store. Calls only the frozen-config runner, so the attempt cap applies."""
import argparse
import json
import subprocess
import sys
import time
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
BLOBS = Path.home() / ".ollama" / "models" / "blobs"
P1 = {"llama3.2:3b", "phi4-mini:latest"}
ap = argparse.ArgumentParser()
ap.add_argument("--want", type=int, default=4)
ap.add_argument("--max-hours", type=float, default=12)
a = ap.parse_args()
t0 = time.time()
while time.time() - t0 < a.max_hours * 3600:
    inv = json.loads(urllib.request.urlopen("http://127.0.0.1:11434/api/tags", timeout=30).read())["models"]
    new = [m for m in inv if m["name"] not in P1 and "embed" not in m["name"] and m["size"] <= 6.5e9]
    partial = any(BLOBS.glob("*partial*"))
    p1_done = (ROOT / "artifacts" / "tables" / "p1-1299132d.csv").exists()
    print(time.strftime("%H:%M"), "new:", [m["name"] for m in new], "partial:", partial, "p1_done:", p1_done, flush=True)
    if len(new) >= a.want and not partial and p1_done:
        tags = [m["name"] for m in sorted(new, key=lambda m: m["modified_at"])[:a.want]]
        subprocess.run(["uv", "run", "python", "scripts/freeze_p2.py", *tags], cwd=ROOT, check=True)
        import yaml
        cap = yaml.safe_load((ROOT / "configs/pilot/p2.yaml").read_text(encoding="utf-8"))["budget"]["max_attempts"]
        subprocess.run(["uv", "run", "python", "scripts/run_pilot.py", "--config", "configs/pilot/p2.yaml", "--max-calls", str(cap)], cwd=ROOT, check=True)
        break
    time.sleep(120)
