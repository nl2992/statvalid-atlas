**5/10.** The completed six-model P3 study adds real evidence, but the project remains below accept-track. Its strongest current contribution is a diagnostic measurement study; the recognition–generation headline remains sensitive to mapping and task construction. I give no credit for planned audits, interventions or unrun models.

I read the requested documents/configs, traced the generator–prompt–scorer–analysis path, and recomputed the six completed P3 tables without modifying files.

**Top five weaknesses, ranked, with the cheapest concrete fix**

1. **The primary generation measurement is unaudited, with a verified P3 extraction error.**  
   In run `p3-qwen3.5_4b-8467a12f`, task `e55170ca22cf`, the generated plan explicitly excludes the course-feedback covariate. The extractor nevertheless adds it to `adjustment_set`; the scorer consequently marks the plan invalid. See [cached plan and extraction](/C:/Users/nigel/Desktop/ACL-27/statvalid-atlas/artifacts/runs/p3-qwen3.5_4b-8467a12f/cache.jsonl:229) and [scoring override](/C:/Users/nigel/Desktop/ACL-27/statvalid-atlas/src/statvalid/scoring/__init__.py:66). This error sits in `specified_invalid`, outside the existing sensitivity statuses.  
   **Cheapest fix:** conduct the blinded, adjudicated mapping audit across *every* status, including supported and invalid. Audit the mechanism-specific choice separately from full-plan validity; rescore cached outputs without new calls.

2. **The positive pooled headline is not robust to the project’s existing mapping sensitivity.**  
   I reproduced **R = .2708, G = .1944, ΔF = +.0764, CI [.0069, .1389]**. But crediting the existing unsupported/contradictory fault rows produces **ΔF = −.0764, CI [−.1319, −.0278]**. This is a sensitivity scenario, not an estimated correction—but it reverses the headline’s sign. [The fault-only output omits these sensitivity columns.](/C:/Users/nigel/Desktop/ACL-27/statvalid-atlas/src/statvalid/analysis.py:103)  
   **Cheapest fix:** report fault-only mapping sensitivity beside ΔF, including its incomplete coverage of extraction error. Frame the present finding as mapper-dependent.

3. **Judgment reporting conflates response bias, format failures and discrimination.**  
   Gemma’s “mostly says invalid” interpretation is incorrect: **27 of its 42 evaluable own-plan judgments lack a strict boolean**. Among its 34 valid plans, 22 judgments are missing, 11 reject and one accepts. Counting missing answers as incorrect is defensible; interpreting them as rejection is not. Likewise, below-majority accuracy alone does not establish “no usable self-judgment signal.” [The summary reports no judgment-missingness breakdown.](/C:/Users/nigel/Desktop/ACL-27/statvalid-atlas/src/statvalid/analysis.py:117)  
   **Cheapest fix:** add accept/reject/missing confusion tables, majority baselines and balanced accuracy from existing outputs. Keep missing responses in the frozen intention-to-evaluate score.

4. **The evidence covers few independent structures, and simple policies saturate validity.**  
   P3 has **four mechanisms and 12 fault lineages**, rather than 144 independent fault scenarios. Domains largely vary within shared templates. Always-reference and the four-phrase public-fact rule both achieve 100% validity; cue controls distinguish efficiency only. Six quantized local models, including three Qwen variants, provide limited model generalization.  
   **Cheapest fix:** first publish mechanism-level results and explicit template coverage. Then prioritize a small set of independently authored, cue-counterbalanced structures over additional model columns. No larger model sweep can repair weak task discrimination.

5. **Some prompt meanings and evaluator meanings disagree.**  
   On intersection-union controls, the scenario permits a conclusion only when *every* test succeeds. Yet the unadjusted proposal explicitly says to “report every p < .05 as a finding,” while its evaluator scores the joint conclusion. These imply different error-control requirements. See [proposal and evaluator](/C:/Users/nigel/Desktop/ACL-27/statvalid-atlas/src/statvalid/procedures/reference/multiplicity.py:55).  
   **Cheapest fix:** independently review these six controls and report an exclusion sensitivity now. Align proposal text and evaluator semantics in a transparently versioned future task set.

**Claims supported now**

- Under the recorded scoring, these six models show heterogeneous recognition–generation differences: three positive and three negative point estimates. The pooled difference is small and positive.
- Mapped free-generation validity is much higher on controls than faults: approximately **83% versus 19%**.
- Several models exhibit strong own-plan acceptance or rejection biases; format failures materially affect Gemma.
- Trivial policies attain perfect validity on these tasks, while sacrificing efficiency on some controls.
- The infrastructure produces useful diagnostics through paired views, controls and executable registry evaluation.

**Claims not supported now**

- A general, robust recognition-over-generation gap.
- Full-workflow statistical validity or invalidity: scoring primarily evaluates the mapped mechanism-specific registry choice.
- Reliable conclusions about frontier models, autonomous research agents or real research workflows.
- Demonstrated checker/repair benefits or practical tool superiority.
- “No usable self-judgment signal” across models.
- A causal explanation that fault recognition succeeds through “flag everything”: marking both proposals invalid cannot pass fault `recognition_either` items.
- The statement that Qwen3:8b is the *only* clearly positive model: the reported Phi and Qwen3.5 intervals also exclude zero.

**Could a scoring/analysis bug change a headline number? Yes—with distinctions.**

- **The recorded pooled ΔF arithmetic and bootstrap reproduce correctly.** I found no arithmetic error in that estimate.
- **A concrete extraction error changes G**, and further adjudication could change the headline. Existing sensitivity already reverses its sign.
- **P3 gates use the wrong endpoint.** [analyse_p3.py](/C:/Users/nigel/Desktop/ACL-27/statvalid-atlas/scripts/analyse_p3.py:23) calls the legacy gate implementation, whose [macro includes controls](/C:/Users/nigel/Desktop/ACL-27/statvalid-atlas/src/statvalid/gates.py:53), contrary to P3’s fault-only primary endpoint. Correcting this changes the gate’s reported inputs, although the pooled ΔF still falls below .15, so it does not rescue the substantive gate failure.
- **Gemma’s behavioral headline changes after separating missing judgments**, even though its intention-to-evaluate accuracy remains numerically correct.

Current evidential status: **DIAGNOSTIC_ONLY**. There is a plausible measurement paper here, but audited endpoint validity and stronger task discrimination are the main barriers to an 8.