"""Stage-1 hardware benchmark (spec §6): 30 calls per local model. Measures latency, throughput, truncation
and whether the answer parses. Correctness is deliberately NOT computed, so model choice cannot depend on
outcomes.

Usage: uv run python scripts/benchmark_models.py llama3.2:3b phi4-mini:latest [...]
Writes artifacts/tables/bench-<date>.csv (timings only). Raw outputs go to artifacts/runs/bench-<date>/ (gitignored).
"""
import json
import sys
import time
from pathlib import Path

import pandas as pd

from statvalid.generators.families import MECHANISMS, generate
from statvalid.providers.local import OllamaProvider
from statvalid.rendering import VIEWS, render, render_extraction
from statvalid.scoring import parse_json

ROOT = Path(__file__).resolve().parents[1]
# 30 prompts: 5 per mechanism, cycling through the 5 views, from the first family of each (fixed, outcome-blind)
PROMPTS = []
for m in MECHANISMS:
    task, _ = generate(m)[0]
    for v in VIEWS:
        PROMPTS.append((m, v, task, render(task, v, 0)))

rows, raw = [], []
stamp = time.strftime("%Y%m%d") + "-" + "+".join(a.replace(":", "_") for a in sys.argv[1:])
for tag in sys.argv[1:]:
    p = OllamaProvider(tag)
    p.complete("Reply with OK.")                     # warm-up (model load), not timed
    for m, v, task, prompt in PROMPTS:
        text = p.complete(prompt)
        r = {"model_id": p.model_id, **{k: p.meta[k] for k in ("quantization", "parameter_size", "family")},
             "mechanism": m, "view": v, **p.last}
        if v == "free_generation":
            r["parsed"] = bool(text.strip())
            ext = p.complete(render_extraction(task, text))
            r["extraction_parsed"] = parse_json(ext) is not None
        else:
            r["parsed"] = parse_json(text) is not None
        r["tok_per_s"] = (r["output_tokens"] or 0) / max(r["seconds"], 1e-6)
        rows.append(r)
        raw.append({"model_id": p.model_id, "view": v, "mechanism": m, "text": text})
d = pd.DataFrame(rows)
(ROOT / "artifacts" / "tables").mkdir(parents=True, exist_ok=True)
d.to_csv(ROOT / "artifacts" / "tables" / f"bench-{stamp}.csv", index=False)
rd = ROOT / "artifacts" / "runs" / f"bench-{stamp}"
rd.mkdir(parents=True, exist_ok=True)
(rd / "raw.jsonl").write_text("\n".join(json.dumps(x) for x in raw), encoding="utf-8")
print(d.groupby("model_id").agg(calls=("view", "size"), median_s=("seconds", "median"), p90_s=("seconds", lambda s: s.quantile(.9)),
                                tok_s=("tok_per_s", "median"), truncated=("done_reason", lambda s: int((s == "length").sum())),
                                parse_rate=("parsed", "mean")).round(2).to_string())
print(d[d.view == "free_generation"].groupby("model_id").extraction_parsed.mean().rename("extraction_parse_rate").round(2).to_string())
