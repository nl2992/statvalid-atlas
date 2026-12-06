# P3 mapping audit protocol

Purpose: measure how often the free-generation extractor (llama3.2:3b, prompt x0.2) puts a plan in the wrong registry
cell. G1 stays NOT_EVALUABLE until this is done; the delta_F headline is mapper-dependent until then (mapping sensitivity
flips the pooled sign, results.md). Codex round 6 also found an extractor error inside `specified_invalid`.

## Materials (generated, not yet annotated)
- `artifacts/audit/audit_p3.csv`: 137 plans, columns audit_id, mechanism, study, plan_text, options, ann1, ann2.
  Shows no extractor label, model or condition.
- `artifacts/audit/audit_p3_KEY.csv`: scoring only; annotators must not open it.
- Sampling (`scripts/make_audit_sheet_p3.py`, seed 20261207): all six models' free_generation plans, stratified by extractor
  status. Quotas: supported 45 of 208, invalid 35 of 72, underspecified 20 of 32, unsupported 20 of 31, contradictory all 17,
  extraction_failure none occurred. Invalid and the three bound statuses are oversampled on purpose: they drive the sensitivity bound.

## Procedure
1. Two annotators who have not seen the key each copy the sheet and fill one column (ann1 / ann2) independently.
   Label = one value from that row's `options` (the mechanism's registry procedure ids, or underspecified |
   unsupported_procedure | contradictory). Use only what the plan text says; do not fix or improve it. Study text
   is for context.
2. A third person adjudicates rows with ann1 != ann2 only, writing `audit_id,adjudicated`. Where the two agree, the agreed
   label is used.
3. Score: `python scripts/score_audit_p3.py --tables <p3 tables> --ann1 a1.csv --ann2 a2.csv --adjudicated adj.csv`.
   Outputs agreement, Cohen kappa, extractor-vs-adjudicated accuracy overall and per status (Wilson CI), and a
   stratum-reweighted corrected G for fault tasks with a bootstrap CI.
4. `python scripts/analyse_p3.py <tables> --audit artifacts/audit/scored/audit_for_gates.csv` gives a G1 verdict
   (agreement and extractor accuracy both >= 0.90, and sensitivity gap within bound).

## Limits
- Corrected G is pooled over models and strata, so it checks the extractor; it does not replace per-model G.
- An adjudicated procedure the scored tables never saw for that task has no known validity and is excluded, and counted.
- The annotators are not independent of the benchmark authors unless external people are used; say which in the paper.
- Self-test: `--selftest` builds synthetic annotators from the extractor labels plus noise to check the pipeline only. Its
  numbers mean nothing about the extractor.

## Hand-off (external annotators)
`artifacts/audit/handoff/`: `annotator1_sheet.csv`, `annotator2_sheet.csv` (each has only the study, plan text, options and
its own empty label column) and `INSTRUCTIONS.md`. Send only this folder, not a repository clone (the key is in git history
of commit 8e81ddb). After both return, `scripts/make_adjudication_sheet.py` produces the disagreement-only sheet for the
adjudicator, who sees no annotator labels. Record who annotated (external, not authors) and any compensation in the paper.
