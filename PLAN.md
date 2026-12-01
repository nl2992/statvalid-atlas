# PLAN — StatValid Atlas

The full specification is in [docs/spec.md](docs/spec.md). Status markers: ✅ done · 🟡 in progress · ⬜ not started.

## Stage 0 (days 1–2): foundations
- ✅ Literature matrix in [docs/novelty_matrix.md](docs/novelty_matrix.md). 7 of 10 sources were read in full text, Luo et al. from truncated HTML; StatLLM and the reproducibility paper are unread. The novelty boundary is narrowed: H1 is the generator–discriminator gap for statistical validity with operating-characteristic gold. ✅ Novelty check 2026-11-30 ([report](docs/novelty_check_2026-11-30.md)): H1 PROCEED, H3 PROCEED WITH CAUTION (LeakBench overlap). ✅ Design corrections built: efficiency and cost-of-conservatism endpoints (evaluator e0.2), and the free_generation view with logged extraction.
- ✅ Definitions for the six mechanisms: [docs/mechanisms.md](docs/mechanisms.md). Reference procedures, criteria and the registry are in `src/statvalid/procedures/`. The generator (`generators/families.py`, g0.2) makes 20 families per mechanism (5 domains × fault/control × 2 sizes).
- ✅ Data policy: [docs/data_policy.md](docs/data_policy.md). Licences are recorded in `data/manifests/` when each external adapter is built; none has been downloaded yet.
- ✅ Independent reference tests for all six mechanisms, against analytic or known cases: exact FWER, peeking inflation, the Kish design effect, the omitted-variable bias formula, the expected maximum of M noisy accuracies, and the leakage flip with availability. Gold validation for g0.2 passes: 115/120 resolvable (decision log 2026-11-30).
- ✅ Mock end-to-end smoke test (`tests/integration/test_smoke_mock.py`): generate → gold → render → mock provider → parse → score, with the cache. Leakage tests are in `tests/leakage/`. 143 tests pass.

## Stage 1 (days 3–5): pilot
- 🟡 P0: 6 mechanisms × 20 families × 3 small local models × 7 calls (5 views + recognition order + free-plan extraction) = 2,520 calls; cap raised to 2,600 (decision log 2026-11-30). Models: llama3.2:3b (benchmarked), phi4-mini (pulling), qwen3.5:4b (held for disk). See docs/run_locally.md.
- Gate: at least 90% of tasks must have gold that can be resolved mechanically before evaluation. Measure the recognition–execution gap and check for template shortcuts.

## Stage 2 (days 6–10)
- ⬜ Independent audit of the generator. Expand to at least 8 mechanisms if that is warranted.
- ⬜ At least five matched-budget baselines from B0–B9. Then freeze the primary hypothesis.

## Stage 3 (days 11–18)
- ⬜ CCVC variant C1 (checklist) and C2 (typed contract plus deterministic validation). Start C3 and C4 only if C2 shows a signal.
- ⬜ Ablations: extraction quality, checker, repair, extra tokens and tools. Measure damage to valid controls.
- ⬜ External adapters: QRData, StatQA and a causal comparator (CausalDS).

## Stage 4 (days 19–25)
- ⬜ Locked confirmatory run: frozen hashes, lockbox, repeated seeds, paired uncertainty, and transfer to held-out mechanisms and templates.

## Stage 5 (days 26–32)
- ⬜ Manuscript, reproducibility report, blinded internal review and release package.

## Go/no-go
These criteria are provisional. Freeze them in the decision log before the final run.
- **Diagnostic:** recognition minus valid generation is at least 10 pp in at least two mechanisms or models, and the gap is not caused by parser or interface artefacts.
- **Method:** at least +5 pp valid execution over the best matched-budget baseline, with the paired 95% CI excluding 0. Damage to valid controls is at most 2 pp. Confirm on at least two held-out mechanism or template families.
- If the checker fails but the diagnostic finding replicates, write a diagnostic paper. If neither holds, stop.
