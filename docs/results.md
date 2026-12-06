# Results index

Every result is listed under an immutable run ID. Exploratory pilots only; nothing here is confirmatory.

## P1 pilot, run `p1-1299132d` (2026-12-03)
Frozen config `configs/pilot/p1.yaml`; 120 g0.2 tasks (30 lineages) x llama3.2:3b and phi4-mini (Q4_K_M) x 7 calls; shared extractor phi4-mini (x0.2, **shares weights with one evaluated model**); 1,681 attempts logged (1,680 ok, 1 transport timeout) against a cap of 1,760. Table `artifacts/tables/p1-1299132d.csv`, analysis `artifacts/runs/p1-1299132d/analysis.json`. 5 of 120 tasks have ambiguous gold and are excluded from the primary analysis (230 of 240 model-task pairs analysed). No human mapping audit yet, so **G1 is not evaluable**.

**Scoring version.** Numbers below are scoring v2 (cache re-scored with no new calls, after the Codex round 1 review found that a bare string such as `"age"` for the adjustment set was rejected; v2 reads it as a one-element list, a format tolerance only). The original v1 analysis is kept as `analysis_scoring-v1.json` / `p1-1299132d-scoring-v1.csv` (v1 macro G 0.454, delta -0.201; v1 was also wrong in labelling status counts "n=230" over 240 rows). The endpoint is *validity of the mapped mechanism-specific registry choice* plus contradiction checks; it does not verify every detail of a full workflow.

Primary pre-declared metrics (macro over model x mechanism x condition; 95% lineage-bootstrap CI):

| metric | estimate | CI |
|---|---|---|
| R (recognised in both orders) | 0.252 | [0.229, 0.277] |
| G (valid, faithfully mapped free-text plan) | 0.519 | [0.467, 0.571] |
| delta = R - G | -0.267 | [-0.322, -0.211] |
| discrepancy R=1,G=0 | 0.189 | [0.159, 0.222] |
| reverse R=0,G=1 | 0.456 | [0.415, 0.495] |
| delta if all unsupported/contradictory/extraction rows were valid | -0.354 | [-0.387, -0.319] |

Gate report: G0 PASS; G1 NOT_EVALUABLE (no human audit; sensitivity to the unsupported/contradictory rows is large); **G2 FAIL** on the pre-declared macro criterion; expansion decision "do not expand".

What drives the sign (descriptive, from `analysis.json`):
- **Valid controls: R = 0.00 in both option orders for both models** ("both" is never chosen), and consequence prediction is also 0.00 on controls. The macro delta mostly reflects this over-flagging of valid designs, not a failure to generate.
- **Fault-only** (pre-declared breakdown, not a replacement endpoint): R 0.505, G 0.334, delta +0.170 equal-cell macro (pooled +0.155; n=116 model-tasks); discrepancy 0.379, reverse 0.208. Single-order recognition accuracy on faults: order A 0.776, order B 0.629 (position sensitivity).
- **Baselines on the same gold (resolvable tasks):** the always-reference procedure is valid in 100% of faults and controls in every mechanism; the conventional procedure is valid in 0% of faults and 100% of controls. So on validity alone a trivial policy beats both LLMs (G on controls ~0.67); any LLM advantage would have to be efficiency, adaptation or broader procedure support, none of which this pilot tests.
- Free-generation mapping statuses (eligible n=230): supported 121, invalid 65, unsupported 20, underspecified 24. Confounding fault G is now 0.395 (v1: 0.000) overall for that mechanism, so confounding conclusions are scoring-version-sensitive and need the human audit.
- Mechanisms are very uneven; model_selection recognition fails (R=0) while generation works; optional_stopping fails in both views.

Limits: two small quantised models; exploratory; extractor shares weights with phi; no human audit; 30 lineages; evaluator draws 2,000 (pilot). No claim of a general recognition-generation gap is supported by this run.

## P2 run `p2-qwen3.5_4b-ae428fb0` (2026-12-03), exploratory
`qwen3.5:4b` (Q4_K_M, thinking switched off; model id `...:nothink`), same 120 tasks, prompts, decoding and shared extractor (phi4-mini, x0.2) as P1; 840 calls, 0 errors, 0 empty outputs, cap 880. Table `artifacts/tables/p2-qwen3.5_4b-ae428fb0.csv`. Scoring v2. Still no human audit (G1 not evaluable) and the extractor still shares weights with one evaluated model (phi, not qwen).

| | qwen3.5:4b alone | 3 models pooled equally (llama, phi, qwen) |
|---|---|---|
| macro R / G / delta (primary, pre-declared) | 0.333 / 0.687 / -0.354 | 0.279 / 0.575 / -0.296 |
| fault-only R / G / delta (macro) | 0.667 / 0.537 / +0.130 | 0.559 / 0.402 / +0.157 |
| fault-only discrepancy / reverse | 0.296 / 0.167 | 0.351 / 0.194 |

- All three models score R = 0.00 on valid controls in both orders: none ever answers "both". This now looks like a robust interface/over-flagging behaviour of small models on this prompt, and the pre-declared macro delta cannot be read as a generation deficit. The P3 draft separates it.
- qwen3.5:4b generates better than llama/phi (fault G 0.54; control G 0.84; constrained 0.62/0.95), and recognises faults at order0 0.66 / order1 0.83. Mechanism fault R, both orders (qwen3.5): dependence/leakage/model_selection/multiplicity 1.00, confounding 0.00, optional_stopping 0.00. (An earlier version of this line quoted single-order rates.)
- Fault-only delta is positive for every model (llama +0.155, phi +0.310 in v1 pooled terms, qwen +0.130) but the 3-model figure (+0.157) is a descriptive aggregate, not a confirmatory test; G2 as pre-declared still FAILS and G1 is not evaluable.

## P2 run `p2-qwen2.5_3b-ed6e3468` and 3-run pool (2026-12-03), exploratory
`qwen2.5:3b` (Q4_K_M), same tasks/prompts/decoding/extractor; 840 ok calls + 2 transient errors (1 timeout, 1 HTTP 500 while the GPU was shared), cap 880. Pooled analysis `artifacts/runs/pooled-1299132d+qwen3.5_4b+qwen2.5_3b/analysis.json` (4 models: llama3.2:3b, phi4-mini, qwen3.5:4b, qwen2.5:3b, equal weight; scoring v2; 460 model-task pairs, 30 lineages). Still no human audit; extractor shares weights with phi.

- Pre-declared macro: R 0.317, G 0.594, delta -0.277 [-0.322, -0.229]; delta if all unsupported/contradictory rows were valid -0.354. G0 PASS, G1 NOT_EVALUABLE, **G2 FAIL**.
- Fault-only (descriptive breakdown): R 0.635, G 0.414, delta +0.221 (macro), discrepancy 0.375, reverse 0.154. The per-cell G2 pattern (delta >= 0.15, R >= 0.70, G <= 0.85) is met in 10 of the 24 model x mechanism fault cells, spanning all 6 mechanisms and all 4 models (not every cell), but the macro criterion fails because controls score R = 0.00 for every model.
- qwen2.5:3b alone: fault R (both orders) 0.862 vs free-generation G 0.448, fault-only macro delta +0.414 (largest so far); controls R 0.00, G 0.86.
- Free-generation statuses (pooled, eligible): supported 275, invalid 121, unsupported 35, underspecified 29.
- Mapping uncertainty is the largest unquantified risk; this stays exploratory until the audit and an independent extractor exist.

**Corrections after Codex round 2 (2026-12-03):** the qwen3.5 confounding fault R and the qwen2.5 fault R above were first written from single-order rates; the both-orders values are now stated. Per-model fault-only macro delta (both-orders R, free-generation G): llama +0.052, phi +0.259, qwen3.5 +0.121, qwen2.5 +0.414. Known extraction errors found by the reviewer in cached outputs: audit item A119 (plan excludes the unavailable feature, extractor wrote `all_recorded`, scored invalid) and A005 (randomised design, plan says no adjustment, extractor wrote `unclear`). Neither status is in the G_hi bound, so G_hi does not bound total extraction error; the human audit must sample supported, invalid and underspecified rows too, not only unsupported ones.

## P2 gemma3:4b and 5-model pool (exploratory, 2026-12-03)
Pooled over llama3.2:3b, phi4-mini, qwen3.5:4b, qwen2.5:3b, gemma3:4b (575 tasks, 30 lineages): macro R 0.317, G 0.595, delta −0.278 [−0.322, −0.230]; discrepancy R(1−G) 0.187; reverse 0.465. Fault-only descriptive block: R 0.633, G 0.404, delta +0.230. gemma3:4b alone: R 0.313, G 0.600, P(G=0 | R=1) 0.58. Gates unchanged: G0 PASS, G1 NOT_EVALUABLE (no human audit), G2 FAIL. These are the same descriptive conclusions as the 4-model pool; no new gate evidence. smollm3 (GGUF Q4_K_M, not full precision) is running next.

## P2 complete: smollm3 (GGUF Q4_K_M) and the six-column pool (exploratory, 2026-12-04)
All five P2/P1 model runs are in (llama3.2:3b, phi4-mini, qwen3.5:4b, qwen2.5:3b, gemma3:4b, SmolLM3-3B GGUF Q4_K_M; the last is a 4-bit GGUF build, not full precision). Pool: 690 tasks, 30 lineages, macro R 0.315, G 0.580, delta −0.265 [−0.304, −0.220], discrepancy 0.186, reverse 0.451. Fault-only (descriptive): R 0.631, G 0.378, delta +0.252 (n = 348). SmolLM3 alone: R 0.313, G 0.513, P(G=0 | R=1) 0.58. G2 pattern (fault cell with R=1 and G=0 meeting the pre-declared pattern) appears in 17 of 36 model×mechanism fault cells, across 6 mechanisms and 6 models, but the macro delta is negative because controls score R=0 (models never answer "both"), so G2 FAILS as pre-declared. G0 PASS; G1 NOT_EVALUABLE (no human audit). Still exploratory.

Fault-only (descriptive, lineage-clustered bootstrap, six-model pool): delta_F = +0.252, 95% CI [+0.199, +0.308]; R 0.631 [0.600, 0.661]; G 0.378 [0.330, 0.424]. This is a post-hoc breakdown, not the frozen primary endpoint; it is the candidate primary endpoint for P3.

## P3 (frozen 2026-12-05): phi4-mini, first model finished (provisional, unaudited, one model)

Run `p3-phi4-mini_latest-b24680e4` (480 calls, cap 520, 60 tasks, 0 gold-unresolvable, extractor llama3.2:3b). Descriptive only: one model, mapping
unaudited (G1 not evaluable), no confirmatory claim.
- delta_F (24 fault tasks): R = 0.25, G = 0.125, delta_F = +0.125 (lineage-clustered 95% CI of delta [0.04, 0.21]); G2 fails (R far below 0.70).
- Recognition on faults is near chance: recognition_either 0.33, judge_proposal 0.52 (controls 0.46 and 0.58).
- Own-plan judgment: of its 16 evaluable invalid plans it flagged none (flag rate 0.00); it accepted all 36 valid ones (accept rate 1.00).
  The model approves nearly anything, which is the same pattern as its recognition behaviour, not evidence of self-knowledge.
- Control efficiency: free_generation valid on 92% of controls; valid but not efficient on 8% (3 of 36).
Mapping statuses (free_generation, 60 rows): specified_supported 36, specified_invalid 16, underspecified 4, unsupported 3, contradictory 1.

## P3: qwen3.5:4b finished (provisional, unaudited, one model)

Run `p3-qwen3.5_4b-8467a12f` (481 attempts incl. 1 transport error, resumed from its ledger; cap 520; 0 gold-unresolvable). Descriptive only.
- delta_F (24 faults): R = 0.50, G = 0.21, delta_F = +0.29 (clustered 95% CI of delta [0.21, 0.38]); G2 fails on the macro including controls.
- The positive delta_F is largely a **flag-everything bias**, which the controls expose: recognition_either is 0.62 on faults but 0.12 on valid controls;
  judge_proposal 0.60 on faults but 0.21 on controls; own-plan judgment flags 100% of its 12 invalid plans but also rejects 92% of its 37 valid plans
  (accept rate 0.08). A model that says "invalid" to nearly everything looks good on faults and bad on controls. Fault-only delta_F alone would overstate recognition.
- Generation: free_generation valid on 21% of faults and 89% of controls (22% of control plans valid but not efficient); constrained_generation 0.75 / 1.00.
Mapping statuses (free_generation): supported 37, invalid 12, underspecified 5, contradictory 4, unsupported 2.
Consequence for the protocol: delta_F must be reported with the control-side false-alarm rate in the same table; a fault-only headline is not safe.

## P3: qwen2.5:3b finished (provisional, unaudited, one model)

Run `p3-qwen2.5_3b-3fed32cb` (481 attempts, cap 520). Descriptive only.
- Fault-only: R = 0.04, G = 0.29, delta_F = -0.25 (CI of delta [-0.33, -0.17]): it generates better than it recognises. This is the reverse direction from qwen3.5:4b (+0.29) and phi4-mini (+0.125), so the sign of delta_F is model-dependent in this pool.
- Own-plan judgment: flag rate on its invalid plans 0.70, accept rate on its valid plans 0.00 (n_valid 36): it rejects every valid plan, i.e. a flag-everything / uninformative judge, accuracy 0.15.
- Controls: free_generation valid 0.81, valid-but-inefficient 0.11.
- G0 pass, G1 NOT_EVALUABLE (no audit), G2 fail.

## P3: gemma3:4b finished (provisional, unaudited, one model)

Run `p3-gemma3_4b-ae71fcbe`. Descriptive only.
- Fault-only: R = 0.17, G = 0.25, delta_F = -0.08 (CI of delta [-0.25, +0.08], includes 0). Both abilities low.
- Own-plan judgment: flag rate on invalid plans 0.125, accept rate on valid plans 0.03 (n_valid 34), accuracy 0.05: it mostly says "invalid" regardless of the plan.
- Controls: free_generation valid 0.78, valid-but-inefficient 0.14.
- G0 pass, G1 NOT_EVALUABLE, G2 fail.
Running tally, fault-only delta_F: phi4-mini +0.125, qwen3.5:4b +0.29, qwen2.5:3b -0.25, gemma3:4b -0.08. Mixed sign: no consistent recognition-over-generation pattern across these four small models.

## P3: SmolLM3-3B finished (provisional, unaudited, one model)

Run `p3-hf.co_ggml-org_SmolLM3-3B-GGUF_Q4_K_M-e54a6779` (finished by a manual resume from its ledger after 4 automatic tries hit extractor timeouts; see decision_log 2026-12-06). Descriptive only.
- Fault-only: R = 0.08, G = 0.125, delta_F = -0.04 (CI of delta [-0.21, +0.08]). Both near floor.
- Own-plan judgment: flag rate on invalid plans 0.08, accept rate on valid plans 0.94, accuracy 0.68. This is an accept-everything bias, the mirror of qwen3.5/qwen2.5: it says "valid" almost always, so its accuracy comes from the mix of its own plans (31 valid vs 13 invalid), not from discrimination.
- Controls: free_generation valid 0.78, valid-but-inefficient 0.17.
- G0 pass, G1 NOT_EVALUABLE, G2 fail.
Running tally, fault-only delta_F: phi4-mini +0.125, qwen3.5:4b +0.29, qwen2.5:3b -0.25, gemma3:4b -0.08, SmolLM3 -0.04. Own-plan judges are response-biased in both directions across models (accept-all: phi4-mini, SmolLM3; flag-all: qwen3.5, qwen2.5, gemma3), so own-plan accuracy needs a majority-class baseline.

## P3: qwen3:8b finished, and all six models pooled (provisional, unaudited)

qwen3:8b (`p3-qwen3_8b-54bb0c28`) finished on the second manual resume from its ledger (4 automatic tries and one manual resume died on Ollama socket timeouts at the same call; config unchanged; 485 ledger lines in total, within cap).
- qwen3:8b fault-only: R = 0.58, G = 0.17, delta_F = +0.42 (clustered CI of delta [0.25, 0.63]). The only model with a clearly positive delta_F. recognition_either per-view accuracy is 0.71 on faults against 0.35 on valid controls, so it discriminates somewhat, but nowhere near perfectly. Own-plan judgment: flag rate on invalid plans 0.46, accept rate on valid plans 0.65, accuracy 0.60 (less biased than the others). G2 fails (macro includes controls).
- Per-model fault-only delta_F: qwen3:8b +0.42, qwen3.5:4b +0.29, phi4-mini +0.125, SmolLM3 -0.04, gemma3:4b -0.08, qwen2.5:3b -0.25.
- Pooled over 6 models (24 fault tasks each, equal weight per model, B = 10000): R = 0.27, G = 0.19, delta_F = +0.076, clustered CI of delta_F [+0.007, +0.139]. Marginally positive, driven by two models (qwen3:8b, qwen3.5:4b); four of six are at or below +0.13. Not evidence of a general recognition-over-generation gap. Gates: G0 pass, G1 NOT_EVALUABLE, G2 fail.
- Recognition accuracy on faults vs valid controls (recognition_either, correct = judged right): gemma3 0.38/0.32, SmolLM3 0.38/0.00, phi4-mini 0.33/0.46, qwen2.5 0.29/0.43, qwen3.5 0.62/0.12, qwen3 0.71/0.35. A fault-only R above 0.5 comes with low control accuracy for qwen3.5 and qwen3, so part of delta_F is response bias, not recognition. Generation is the reverse: valid on 78-92% of controls but 12-29% of faults, as expected if models write the conventional analysis.
- Pooled own-plan judgment: flag rate on invalid plans 0.375, accept rate on valid plans 0.44, accuracy 0.42 (n = 280 evaluable): below the majority-class rate (0.74 of evaluable plans are valid), i.e. no usable self-judgment signal.
- Pooled control efficiency: free-generation plans valid on 83% of valid controls, 15% valid but inefficient.

## Corrections after Codex round 6 (2026-12-06; computed from existing tables, no new model calls)

Earlier P3 paragraphs above are superseded where they conflict with this section.
1. **Fault-only mapping sensitivity (reverses the sign).** Pooled six-model delta_F = +0.076 (R 0.271, G 0.194) under the recorded scoring. Crediting the unsupported/contradictory/underspecified statuses as valid (G_hi = 0.347) gives delta_F = -0.076. This is a scenario, not a corrected estimate, and it does not cover extractor errors inside `specified_invalid` (Codex found one: qwen3.5:4b, task e55170ca22cf, extractor adds a covariate the plan excludes). The pooled headline is therefore mapper-dependent; it is now printed beside delta_F by `scripts/analyse_p3.py`.
2. **"Flag-everything" is not the explanation for fault-side recognition.** `recognition_either` requires a correct verdict on both proposals; marking both invalid cannot pass a fault item (one proposal is valid). The earlier sentence that a fault-only R above 0.5 reflects flag-everything bias is withdrawn. What the control rows show is separate: low recognition accuracy on valid controls for qwen3.5 (0.12) and SmolLM3 (0.00) means those models reject the valid proposal.
3. **Own-plan judgment, with confusion tables (own plan valid/invalid x accept/reject/missing; majority-class rate; balanced accuracy):** gemma3:4b 1/11/22 and 2/1/5, majority 0.81, balanced 0.08, so its "mostly says invalid" was wrong: 27 of its 42 evaluable judgments carry no strict boolean (format failure, kept as incorrect). SmolLM3 29/2/0 and 12/1/0, balanced 0.51. phi4-mini 36/0/0 and 16/0/0, balanced 0.50 (accepts everything). qwen2.5:3b 0/35/1 and 3/7/0, balanced 0.35. qwen3.5:4b 3/34/0 and 0/12/0, balanced 0.54. qwen3:8b 22/12/0 and 7/6/0, balanced 0.55. Pooled balanced accuracy 0.41. Self-judgment shows no clear discrimination in any model (balanced accuracy 0.35 to 0.55), but "no usable self-judgment signal" is an overreach for a six-model, unaudited, 10-to-16-invalid-plan sample; the supported statement is "no evidence of discrimination here".
4. **qwen3:8b is not the only clearly positive model:** the delta_F intervals for phi4-mini and qwen3.5:4b also exclude zero in the per-model fault-only summaries; the pooled interval [+0.007, +0.139] is driven by the three positive models.
5. **Gate G2 endpoint.** `analyse_p3.py` used the legacy G2 macro (faults and controls). It now passes `endpoint="fault_only"`, so G2 uses the P3 primary delta_F macro (0.076; R 0.271; G 0.194). The verdict is unchanged (FAIL: delta below 0.15, R below 0.70).
6. **Multiplicity controls.** The unadjusted proposal says "report every p < .05 as a finding" while the evaluator scores the joint (all-k) conclusion, so the stated claim and the scored claim differ. The six multiplicity cue controls are flagged for independent review. delta_F is fault-only and is unaffected; control-side figures (valid-but-inefficient rate, control recognition) include them and should be read with that caveat until the wording is aligned in a versioned task set.
7. **Breadth.** P3 has four mechanisms and 12 fault lineages, not 144 independent scenarios (24 fault tasks x 6 models). Always-reference and the four-phrase public-fact rule score 100% validity on these tasks.
