#!/bin/bash
# Sequential P3 runs, small models first, qwen3:8b last (resumes its ledger); gemma3:12b dropped. Hard cap 520 attempts per model (frozen).
# A run that dies on a transport error (e.g. Ollama socket timeout) is resumed from its append-only ledger, at most 4 times per model
# (predeclared transport-error retry; failed attempts stay in the ledger and count toward the cap). Log: artifacts/runs/p3-all.log
cd "$(dirname "$0")/.."
export PYTHONPATH=src
for c in qwen3.5_4b qwen2.5_3b gemma3_4b hf.co_ggml-org_SmolLM3-3B-GGUF_Q4_K_M phi4-mini_latest qwen3_8b; do
  for try in 1 2 3 4; do
    echo "== $c try $try $(date +%T)"
    if .venv/Scripts/python scripts/run_p3.py --config configs/pilot/p3-$c.yaml --max-calls 520 2>&1 | tail -2; then :; fi
    ls artifacts/tables/p3-${c}-*.csv 2>/dev/null | grep -v smoke >/dev/null && break
  done
done
echo "ALL DONE $(date +%T)"
