**4/10 — unchanged from round 1.** The fixes and P2 runs improve the diagnostic evidence, but the main measurement remains unaudited and demonstrably mislabels some plans. This is not yet accept-track. I give no credit for the unexecuted P3 protocol.

I independently recomputed the pooled point estimates from the three scored CSVs: **R = 0.31736, G = 0.59398, Δ = −0.27662**. Fault-only macro Δ is **+0.22083**. These match the pooled analysis.

**Top five weaknesses, ranked**

1. **Generation labels remain unreliable, including outside the reported sensitivity analysis.**  
   In P1, audit item **A119**, phi explicitly excludes final audited revenue because it becomes available after the forecast period. The extractor nevertheless returns `feature_set: all_recorded`; the scorer assigns `specified_invalid`. Item **A005** explicitly says no adjustment is needed under random assignment, yet extraction returns `adjustment_set: unclear`. Neither status is included in `BOUND_STATUSES`. The 120-row audit sheet still has zero completed annotations.  
   **Cheapest fix:** complete blinded adjudication of cached outputs, sampling supported, invalid and underspecified rows as well as unsupported ones; include P2. Publish a versioned rescore and measure extraction errors across statuses. An independent extractor alone would not establish correctness. See [sensitivity implementation](C:/Users/nigel/Desktop/ACL-27/statvalid-atlas/src/statvalid/analysis.py:19).

2. **The primary comparison does not isolate recognition versus generation competence.**  
   Every evaluated model scores zero on valid controls in both recognition orders. Recognition also requires two successful responses while generation requires one. The negative macro Δ consequently combines interface behavior, conservatism and statistical decisions. More models reproducing that behavior strengthens the observation, not its interpretation as a competence gap.  
   **Cheapest fix:** retain the frozen primary result, foreground fault/control separation and report answer distributions, single-order accuracy and order consistency. Establish interface robustness prospectively on fresh lineages before making a broader gap claim. [Pairing logic](C:/Users/nigel/Desktop/ACL-27/statvalid-atlas/src/statvalid/analysis.py:23).

3. **The apparent dataset breadth exceeds its structural breadth.**  
   The 120 tasks largely instantiate six design patterns across five domain vocabularies and two regimes. P2 adds models, but reuses those same tasks; it supplies no independent template replication. The lineage bootstrap appropriately clusters descendants, but cannot establish transfer beyond this construction.  
   **Cheapest fix:** hand-author a small balanced set with genuinely different statistical structures, validate its gold before inference, and test the finding there. Adding more noun substitutions has little value. [Generator](C:/Users/nigel/Desktop/ACL-27/statvalid-atlas/src/statvalid/generators/families.py:158).

4. **The generation endpoint measures a narrow registry decision, with limited evidence of workflow usefulness.**  
   Except for contradiction markers, correctness follows one mechanism-relevant field. It does not establish that the proposed estimator, estimand, preprocessing and uncertainty procedure collectively implement the evaluated method. The always-reference policy is valid on every resolvable task. A benchmark need not demonstrate an LLM advantage, but these results establish limited adaptive workflow competence.  
   **Cheapest fix:** retain the narrowed endpoint wording and audit credited plans for consequential mismatches. Put deterministic baselines beside every result. Defer efficiency conclusions for leakage controls until the evaluator mismatch is corrected. [Scoring](C:/Users/nigel/Desktop/ACL-27/statvalid-atlas/src/statvalid/scoring/__init__.py:44).

5. **Model coverage remains narrow for the intended research-assistant application.**  
   Four small Q4 configurations provide more evidence than two, but two are Qwen configurations, qwen3.5 runs without thinking, and phi remains the sole extractor while also being evaluated. No substantially stronger configuration has been tested.  
   **Cheapest fix:** after stabilizing labels, evaluate one stronger model on a balanced, prospectively fixed subset with human-adjudicated mapping. Until then, restrict conclusions to the recorded configurations.

**Claims currently supported**

For `p1-1299132d`, `p2-qwen3.5_4b-ae428fb0` and `p2-qwen2.5_3b-ed6e3468`:

- Under scoring v2, the pooled primary macro gap is negative; **G2 fails**.
- There is a descriptive fault-only discrepancy: macro **R = 0.635, G = 0.414, Δ = +0.221**. Each model has a positive fault-only macro Δ, ranging from approximately **+0.078 to +0.413**.
- Valid-control recognition fails across all four configurations under this interface.
- The recorded evaluator resolves **115/120 tasks**, with G0 passing.
- Mapping uncertainty remains material: even the restricted sensitivity calculation spans **7.75 percentage points**, exceeding the frozen five-point limit. **G1 is not evaluable.**
- The always-reference baseline achieves 100% validity on resolvable tasks under this evaluator.

**Claims currently unsupported**

- A general recognition–generation gap in LLM statistical competence.
- That the observed gap survives faithful mapping and interface controls.
- Validity of complete model-written research workflows.
- Generalization to stronger assistants, new statistical structures or real research workflows.
- Checker effectiveness, repair benefit or superiority to matched-budget alternatives.
- Confirmatory replication. P2 reuses exploratory tasks; P3 remains a draft.

**Could a scoring or analysis bug change a headline number? Yes.**

- **Remaining scoring-pipeline error:** A119’s cached prose and extraction disagree on precisely the field being scored. Correcting that field under the declared endpoint would increase pooled macro G by approximately **0.21 percentage points** and decrease Δ correspondingly. This is a diagnostic counterfactual, not an adjudicated rescore. Its frequency remains unknown.
- **Incomplete extraction sensitivity:** `G_hi` credits unsupported, contradictory and extraction-failure rows, but excludes incorrectly mapped invalid and underspecified rows. The demonstrated examples show why it cannot bound total extraction error. It also leaves possible false-positive supported mappings unbounded.
- **Known evaluator mismatch remains:** `forecast_time_features` always uses only x, even when w is available in controls. This changes efficiency and conservatism results; it does not change the present primary validity headline. [Evaluator branch](C:/Users/nigel/Desktop/ACL-27/statvalid-atlas/src/statvalid/procedures/reference/leakage.py:44).
- **Some results prose is inconsistent with the CSVs:** qwen3.5 confounding fault R is **0.00**, not 0.50. Qwen2.5 fault R is approximately **0.863 macro**, not 0.93. The G2 pattern occurs in **10/24 model–mechanism cells**, spanning all six mechanisms and four models; it does not hold throughout that grid.
- Round 1’s scalar-adjustment and status-denominator bugs **are fixed**. I found no arithmetic error in the current pooled primary point estimates.

**Status: DIAGNOSTIC_ONLY.** No files were modified. Verification used `Get-Content`, `Import-Csv`, `ConvertFrom-Json`, `Group-Object` and `Measure-Object` on source, scored tables and cached outputs. Python execution was denied, so I inspected the bootstrap implementation but did not independently rerun its intervals.