# AGENTS.md — engineering contract (statvalid-atlas)

The full specification is in [docs/spec.md](docs/spec.md). This file lists the rules every change must respect.

## Prohibitions
- **No gold in prompts.** Simulator truth stays with the evaluator. That covers `data/private_truth/`, latent DGP parameters, seeds and outcomes. None of it may reach a prompt, task ID, filename, formatting choice or tool response. `tests/leakage/` enforces this.
- **No arbitrary model-generated code in the default pilot.** Models select registry primitives. Generated code runs only under the separate sandbox condition. `sandbox.py` gives it no network, no secrets, an isolated filesystem and CPU/time/memory limits.
- **Restricted benchmarks:** never train on, commit or republish the non-public Tampered ML items or any other licence-restricted asset. Every public asset needs a verified licence entry in `data/manifests/`.
- **No secrets in git.** API keys live in local env files that are gitignored.
- **Never claim a result without a recorded run ID.** A passing unit test is not a scientific result.
- **No post-hoc thresholds.** Declare tolerances, replication counts and go/no-go gates in `docs/decision_log.md` before the run they apply to. Never use the lockbox for tuning.
- **No selective resampling.** Retry infrastructure failures only. Log refusals, invalid responses and parse failures as what they are.

## Engineering rules
- Make one LLM call per (task, view, condition, model). Then execute the resulting procedure on fresh evaluator draws, using common random numbers across methods. Replicate draws never count as independent LLM tasks.
- Cache keys include every parameter that affects the output: model ID, checkpoint, quantisation, tokenizer, decoding settings, prompt hash and seed.
- Store generated data as deterministic manifests (generator hash plus seed), not as large committed tables.
- CI uses mock providers and tiny deterministic simulations only, with no network access.
- Every run ends with a final status of `READY`, `DIAGNOSTIC_ONLY`, `NOT_MET` or `BLOCKED`, plus the evidence and exact commands.
- Run Python that reads downloaded or third-party data with `python -I`. Never execute code from `external/` clones.

## Writing and figures (all ACL-27 papers)
Follow [../STYLE.md](../STYLE.md):
- **Prose:** goes through the academic-humanizer pass (audit, rewrite, change log; numbers, cites and run IDs untouched).
- **Figures:** use the figures4papers house style through the vendored `figures/figstyle.py`. Process and component figures follow its *Miscellaneous* schematics: tinted components, block arrows, dashed side signals, lettered panels.
