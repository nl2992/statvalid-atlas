# Results index

Every result is listed under an immutable run ID. Exploratory pilots only; nothing here is confirmatory.

## P1 pilot, run `p1-1299132d` (2026-12-03)
Frozen config `configs/pilot/p1.yaml`; 120 g0.2 tasks (30 lineages) x llama3.2:3b and phi4-mini (Q4_K_M) x 7 calls; shared extractor phi4-mini (x0.2, **shares weights with one evaluated model**); 1,681 attempts logged (1,680 ok, 1 transport timeout) against a cap of 1,760. Table `artifacts/tables/p1-1299132d.csv`, analysis `artifacts/runs/p1-1299132d/analysis.json`. 5 of 120 tasks have ambiguous gold and are excluded from the primary analysis (230 of 240 model-task pairs analysed). No human mapping audit yet, so **G1 is not evaluable**.

Primary pre-declared metrics (macro over model x mechanism x condition; 95% lineage-bootstrap CI):

| metric | estimate | CI |
|---|---|---|
| R (recognised in both orders) | 0.252 | [0.229, 0.277] |
| G (valid, faithfully mapped free-text plan) | 0.454 | [0.427, 0.479] |
| delta = R - G | -0.201 | [-0.231, -0.167] |
| discrepancy R=1,G=0 | 0.206 | [0.179, 0.237] |
| reverse R=0,G=1 | 0.407 | [0.390, 0.421] |
| delta if all unsupported/contradictory/extraction rows were valid | -0.354 | [-0.387, -0.319] |

Gate report: G0 PASS (>= 90% resolvable in every mechanism); G1 NOT_EVALUABLE; **G2 FAIL** on the pre-declared macro criterion. By the protocol the expansion decision is "do not expand".

Why the macro delta is negative (read before interpreting):
- **Valid controls: R = 0.00 for both models.** On controls the correct recognition answer is "both"; neither model ever gave it (always picked one proposal). The consequence view is also 0.00 on controls (both models always predict "worse than reported"). Fault: R = 0.49, G = 0.26.
- Fault-only (a pre-declared breakdown, not a redefined endpoint): delta = +0.233; P(G=0 | R=1) = 0.825 (57 recognised faults); four cells on faults: both 0.086, discrepancy 0.405, reverse 0.172, neither 0.336. llama delta +0.155, phi +0.310.
- Fault cells meeting the G2 per-cell pattern (delta >= 0.15, R >= 0.70, G <= 0.85): 5 cells across 4 mechanisms and 2 models; but the macro criterion fails, so G2 FAILS as written.
- Mechanisms are very uneven (fault R / G, llama | phi): multiplicity 1.00/0.00 | 1.00/0.78; dependence 1.00/0.33 | 0.56/0.00; leakage 0.40/0.00 | 1.00/0.00; confounding 0.10/0.00 | 1.00/0.00; model_selection 0.00/1.00 | 0.00/0.90 (recognition fails, generation works); optional_stopping 0.00/0.10 | 0.00/0.00 (both fail).
- Recognition shows strong position sensitivity (phi fault order A 0.83 vs order B 0.59).
- Free-generation mapping statuses (n=230): supported 106, invalid 72, **unsupported_procedure 37 (34 in confounding)**, underspecified 25. The confounding G = 0 is therefore entirely mapping-driven (G_hi = 1.00): the extractor's adjustment-set output is mostly outside the strict {common cause} rule. This is exactly what the human audit must resolve before any confounding claim.

Limits: two small quantised models; exploratory; extractor shares weights with phi; no human audit; 30 lineages; evaluator draws 2,000 (pilot). No claim of a general recognition-generation gap is supported by this run.
