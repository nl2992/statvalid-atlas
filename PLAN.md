# PLAN — StatValid Atlas

The full specification is in [docs/spec.md](docs/spec.md). Status markers: ✅ done · 🟡 in progress · ⬜ not started.

## Stage 0 (days 1–2): foundations
- 🟡 Literature matrix in [docs/novelty_matrix.md](docs/novelty_matrix.md); the PDFs are listed in `papers/manifest.csv`. Each row still has to be filled after reading the paper. Read the full CausalDS paper before freezing the causal tasks.
- ⬜ Definitions for the six mechanisms: multiplicity, optional stopping, dependence, leakage, model selection and confounding.
- ⬜ Data policy, with licences recorded in `data/manifests/`.
- 🟡 Independent reference tests. Done so far: the multiplicity check (exact FWER = 1−(1−α)^k; Holm controls FWER) and the optional-stopping check (repeated peeking inflates type-I error; a fixed horizon does not). Both are in `src/statvalid/procedures/reference/` and `tests/unit/`.
- ⬜ Mock end-to-end smoke test: generate → mock provider → score.

## Stage 1 (days 3–5): pilot
- ⬜ P0: 6 mechanisms × 20 families × 3 small models × 4 views = 1,440 calls, capped at 2,000. Choose the model IDs after benchmarking 30 calls on local hardware.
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
