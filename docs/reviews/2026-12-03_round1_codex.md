**4/10.** The project has a traceable exploratory pilot and useful diagnostic observations. It is not currently accept-track: the central generation measure has demonstrated extraction artifacts, the proposed general gap is unsupported, and the evidence covers a narrow set of templates and small models. I evaluated it within the requested cooperating-operator workflow scope.

For run `p1-1299132d`, I independently recomputed the primary point estimates from the scored CSV: **R = 0.2523, G = 0.4537, Δ = −0.2014**. The arithmetic matches the report.

**Top five weaknesses, ranked**

1. **Generation correctness is not yet a trustworthy measurement.** The scorer rejects scalar adjustment names such as `"adjustment_set": "age"` because `_adj_set` requires a list. Cached prose explicitly describes adjusting for age, yet receives zero credit. I found **15 eligible rows** where the extracted scalar exactly names the required confounder. G1 also has no human audit, and its current sensitivity is **15.28 percentage points**, exceeding the frozen five-point limit.  
   **Cheapest fix:** adjudicate the existing cached plans with two blinded reviewers; distinguish formatting errors, extraction errors and genuinely unsupported methods. Publish a versioned rescore without additional model calls. Preserve the original analysis. See [scoring](/C:/Users/nigel/Desktop/ACL-27/statvalid-atlas/src/statvalid/scoring/__init__.py:31).

2. **The gap mixes statistical competence with response-interface behavior.** Recognition requires success in both orders; generation gets one response. Both models score zero on controls in each recognition order because they never choose “both.” Thus the macro gap strongly reflects failure to accept two valid proposals. That is an observation, but it does not isolate knowing versus doing.  
   **Cheapest fix:** use cached responses to report single-order accuracy, order consistency, answer distributions and fault/control results separately. Retain the frozen primary endpoint. Any revised recognition interface needs a prospectively declared run on new lineages. See [pairing logic](/C:/Users/nigel/Desktop/ACL-27/statvalid-atlas/src/statvalid/analysis.py:23).

3. **The benchmark measures a small set of template-specific decisions.** The 120 instances comprise six mechanisms, five domain variants and two sizes with matched controls. Within most mechanisms, domains largely change vocabulary while preserving the design and latent regimes. Thirty lineage clusters do not establish transfer across independently constructed statistical problems.  
   **Cheapest fix:** first report deterministic conventional and always-reference baselines on the existing gold. Then test a small, independently authored set of new structural templates rather than adding more domain substitutions. See [generator](/C:/Users/nigel/Desktop/ACL-27/statvalid-atlas/src/statvalid/generators/families.py:157).

4. **“Valid, faithfully mapped free-text plan” overstates what execution verifies.** Apart from contradiction markers, scoring maps one mechanism-relevant field to a fixed registry implementation. It does not establish that the complete proposed estimator, uncertainty calculation, preprocessing and reporting procedure matches that implementation.  
   **Cheapest fix:** describe the current endpoint as *validity of the mapped mechanism-specific registry choice*. Audit supported plans for consequential omitted or incompatible details before claiming full workflow validity. See [mapping and scoring](/C:/Users/nigel/Desktop/ACL-27/statvalid-atlas/src/statvalid/scoring/__init__.py:38).

5. **Model coverage cannot support conclusions about contemporary research assistants.** Evidence consists of two small Q4 models, with phi also supplying the shared extractor. The empty method modules provide no evidence of checker effectiveness or advantage over critique/tool use. A measurement paper need not introduce a checker, but it still needs a robust empirical finding.  
   **Cheapest fix:** after stabilizing scoring, evaluate one substantially stronger model on a balanced, prospectively specified subset with human-adjudicated mapping. Keep current conclusions restricted to the two evaluated configurations.

**Claims supported now**

- Under the recorded scoring rules, this pilot has **negative macro recognition-minus-generation accuracy** and fails G2.
- There is a **descriptive fault-only discrepancy**: pooled Δ = +0.233, with 47 generation failures among 57 recognized fault cases.
- Recognition exhibits substantial position sensitivity and blanket rejection of valid controls.
- Gold is mechanically resolvable for 115/120 tasks under the declared evaluator and ambiguity rule.

**Claims not supported now**

- A general recognition–generation gap in LLM statistical competence.
- A genuine confounding-generation failure rate of 100%.
- Reliable validity of complete model-written workflows.
- Transfer to stronger models, new structural templates or real research workflows.
- Checker/repair effectiveness, superiority to matched-budget baselines, or confirmatory replication.

**Could a bug change a headline number? Yes.**

- **Demonstrated headline sensitivity:** accepting the exact-name scalar adjustment format would change at least the 15 identified eligible rows under the current relevant-field criterion. That would increase macro G by roughly **6–7 percentage points** and make Δ correspondingly more negative. This is a diagnostic counterfactual, not an adjudicated corrected result.
- **Definite reporting bug:** mapping-status counts labelled “n=230” actually cover 240 rows. Eligible counts are **106 supported, 65 invalid, 35 unsupported, 24 underspecified**. `summarise` counts statuses before applying eligibility. This does **not** change the primary R/G/Δ. See [analysis](/C:/Users/nigel/Desktop/ACL-27/statvalid-atlas/src/statvalid/analysis.py:95).
- **Secondary evaluator mismatch:** `forecast_time_features` always uses only x, even when w is available at forecast time in controls. This can manufacture an efficiency penalty for an availability-respecting policy. It does not change the current primary validity headline. See [leakage evaluator](/C:/Users/nigel/Desktop/ACL-27/statvalid-atlas/src/statvalid/procedures/reference/leakage.py:44).
- The reported fault-only +0.233 is **pooled**; equal-cell macro averaging gives **+0.245**. Label that aggregation explicitly.

**Status: DIAGNOSTIC_ONLY.** No files were modified. Verification used `Get-Content`, `Import-Csv`, `Group-Object`, `Measure-Object` and cached JSON inspection. Python execution was denied by the environment, so I inspected the bootstrap implementation but did not independently rerun its confidence intervals.