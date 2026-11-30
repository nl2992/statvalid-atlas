# Data policy

## Generated data (Stage 0–1)

- Task families come from `src/statvalid/generators/families.py` (version string `GENERATOR_VERSION`). Gold draws come from the reference modules, seeded by `Truth.eval_seed`.
- Nothing generated is committed as a large table. A generator version plus seeds regenerates everything. Only small summary tables, such as `artifacts/tables/gold-<version>-<draws>.csv`, are committed.
- Evaluator truth (latent parameters, seeds, conditions) never leaves the evaluator. `tests/leakage/` checks every rendered view.

## Model outputs

- Raw outputs are cached append-only in JSONL. The cache key covers the model ID, decoding settings, prompt hash and seed (`statvalid.providers.cache_key`).
- Caches of real model runs go under `artifacts/runs/<run_id>/`, which is gitignored. A run manifest with hashes is committed with each result.

## Third-party benchmarks (Stage 3 external adapters)

Before any external asset is used:
1. Add a manifest entry in `data/manifests/<asset>.yaml` with the source URL, version, licence, SHA256, size, the date checked, and the permitted use.
2. Store the asset under `data/public/`, which is gitignored. Read it only with `python -I`.
3. Respect each asset's restrictions:
   - **Tampered ML (Ebadian et al.):** only the public subset. The restricted items need a separate request; never train on them or republish them.
   - **CausalDS, StatABench, StatQA, QRData, SPOT:** verify the licence at adapter time and record it. None is recorded yet.
   - **StatLLM:** CC BY 4.0 per its Zenodo record. Confirm this when it is downloaded.
4. Treat external benchmarks as external validation only: no fitting or tuning on them, and their contamination risk is discussed.

## Paper PDFs

`papers/pdf/` is gitignored and is for reading only. `papers/manifest.csv` records the sources.

## Approvals

- Downloading model weights, calling a paid API, or downloading a dataset each needs the user's approval first (spec §3; workspace rule).
- Stage 1 model IDs will be proposed, with their sizes and licences, before anything is downloaded.
