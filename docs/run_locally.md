# Run locally (Ollama)

Stage-1 models run on this machine through [Ollama](https://ollama.com/), which serves only on `127.0.0.1:11434`. No API keys are involved and nothing leaves the machine.

## Machine (as of 2026-11-30)

| part | value | consequence |
|---|---|---|
| GPU | NVIDIA RTX 4060 Laptop, 8 GB VRAM | one ~4B model at 4-bit fits in VRAM at a time |
| RAM | 16 GB | fine for one model plus the evaluator |
| Disk C: | about 14 GB free before Ollama, about 9.7 GB after installing it | **the binding limit**; see below |

## Install

The user approved this on 2026-11-30.

```powershell
winget install --id Ollama.Ollama --exact --silent --accept-package-agreements
```

- Installed version: 0.40.19 (MIT), from `github.com/ollama/ollama/releases`; winget verified the installer hash.
- The executable is `%LOCALAPPDATA%\Programs\Ollama\ollama.exe`. The background server starts automatically; check it with:

```powershell
Invoke-WebRequest -UseBasicParsing http://127.0.0.1:11434/api/version
```

## Models

These are the approved Stage-1 lineup. Sizes come from the Ollama registry manifests, checked before pulling.

| tag | family | size | licence | status |
|---|---|---|---|---|
| `llama3.2:3b` | Meta Llama | 2.02 GB | Llama 3.2 Community Licence (acceptable-use policy applies) | pulled; benchmarked 2026-11-30: median 1.8 s per call, 98 tok/s, 1 of 30 truncated, 97% parse |
| `phi4-mini:latest` | Microsoft Phi (3.8B) | 2.49 GB | MIT | pulled; benchmarked 2026-12-01: median 1.9 s per call, 80 tok/s, 1 of 30 truncated, 100% parse |
| `qwen3.5:4b` | Alibaba Qwen | 3.32 GB (bundles a vision projector) | Apache 2.0 | **held**: pulling it would leave about 1.9 GB free on C: |

Pull a model with:

```powershell
& "$env:LOCALAPPDATA\Programs\Ollama\ollama.exe" pull llama3.2:3b
```

Weights go to `%USERPROFILE%\.ollama\models`. To put them on another drive, set `OLLAMA_MODELS` to a folder there and restart Ollama before pulling.

After pulling, record each model's tag, digest, quantisation and licence (checked on its model card) in `data/manifests/models.yaml`. The digest and quantisation are also part of every cache key: `OllamaProvider.model_id` = `ollama:<tag>@<digest12>:<quant>`.

## Use from code

```python
from statvalid.providers.local import OllamaProvider
from statvalid.runner import run

p = OllamaProvider("llama3.2:3b")   # greedy decoding: temperature 0, seed 0, max 512 tokens, num_ctx 4096
df = run(p, draws=2000, cache_path=Path("artifacts/runs/<run_id>/cache.jsonl"))
```

`free_generation` sends one extra extraction call. By default the extractor is the same model; pass `extractor=` to use a fixed one instead. Both IDs are logged in every row.

## Benchmark (spec §6, 30 calls per model)

```powershell
uv run python scripts/benchmark_models.py llama3.2:3b phi4-mini:latest
```

The benchmark reports latency, throughput, truncation and parse rates only, never correctness, so the choice of model cannot depend on outcomes. Timings go to `artifacts/tables/bench-<date>.csv`; raw outputs go to `artifacts/runs/bench-<date>/`, which is gitignored.

## Housekeeping

- To list or remove models:

```powershell
& "$env:LOCALAPPDATA\Programs\Ollama\ollama.exe" list
```

```powershell
& "$env:LOCALAPPDATA\Programs\Ollama\ollama.exe" rm <tag>
```

- To uninstall Ollama:

```powershell
winget uninstall --id Ollama.Ollama
```

  Also delete `%USERPROFILE%\.ollama` to reclaim the space the weights use.
