**4/10 — unchanged from round 4; below the 8/10 accept-track threshold.** The fixes improve the design, but P3 has no model evidence. Existing runs still fail the declared primary gate, with mapping validity unaudited. For example, `p1-1299132d` reports macro delta −0.267. The fault-only signal remains exploratory.

Remaining flaws, with cheapest fixes:

- **The new controls do not defeat the validity shortcut.** `p3-baselines.json` gives always-reference and the keyword rule 100% validity; their control efficiency falls to 25/36. These controls test adaptation through efficiency, while primary `delta_F` excludes controls entirely. **Fix:** predeclare a separate control-efficiency/adaptation gate and report it alongside `delta_F`; do not interpret validity alone as substantive reasoning.

- **Multiplicity has a procedure–gold mismatch.** The registry’s unadjusted procedure says “report every p < .05 as a finding,” but `conclude="all"` scores only the joint conclusion. Those are different reporting contracts. The intersection-union calculation itself is reasonable. **Fix:** explicitly encode joint-only reporting in the procedure and mapped plan, and test that individual claims are not silently granted validity.

- **Collider controls disclose insufficient grounds for the efficiency label.** A fixed attribute can be safe to adjust for without being prognostic; the evaluator supplies a strongly prognostic relationship. “Clinic satisfaction rating” as an immutable attribute is also implausible. **Fix:** use plausible fixed attributes and state their known baseline prognostic role in the public scenario.

- **Own-plan judgment inherits the unresolved measurement problem.** It scores only supported/invalid mappings, excluding other statuses; therefore its accuracy concerns a selected subset. Known extraction mistakes also occur outside the old uncertainty bound. **Fix:** blind, stratified human adjudication across every mapping status; report evaluable coverage and sensitivity bounds alongside own-plan accuracy.

- **Breadth remains mostly template variation.** P3 has four mechanisms, only 12 fault-bearing lineages, and counterexamples for two mechanisms. More draws or domain nouns do not establish structural generalization. **Fix:** add a few genuinely different dependence/preprocessing decision structures, or restrict claims explicitly to these templates.

- **The evidence package is not frozen or fully traceable.** Config text still says “48” despite 60 tasks; extractor/models remain TBD; baseline gold uses 2,000 draws versus P3’s 10,000, and its JSON lacks a run ID/task digest. **Fix:** reconcile metadata, record the baseline run and exclusions, audit mappings, then freeze and run P3—including a stronger model.

The own-plan view and cue controls deserve design credit. They do not yet warrant an evidence-score increase.