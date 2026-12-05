#!/bin/bash
# Sequential P3 runs, small models first, qwen3:8b last (resumes its ledger); gemma3:12b dropped. Hard cap 520 attempts per model (frozen). Logs to artifacts/runs/p3-all.log
cd "$(dirname "$0")/.."
export PYTHONPATH=src
for c in phi4-mini_latest qwen3.5_4b qwen2.5_3b gemma3_4b hf.co_ggml-org_SmolLM3-3B-GGUF_Q4_K_M qwen3_8b; do
  echo "== $c $(date +%T)"
  .venv/Scripts/python scripts/run_p3.py --config configs/pilot/p3-$c.yaml --max-calls 520 2>&1 | tail -3
done
echo "ALL DONE $(date +%T)"
