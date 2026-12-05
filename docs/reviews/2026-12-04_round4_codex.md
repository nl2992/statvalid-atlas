**4/10 on evidence now.** P1/P2’s six-model pool has primary Δ = −0.265, G2 fails, and G1 remains unaudited. Fault-only Δ = +0.252 is exploratory. P3 has no recorded model results; its unit tests do not raise the evidence score.

Concrete flaws and cheapest fixes:

- **Collider gold exceeds the disclosed facts.** The evaluator assumes `C = aX + bY + noise`; the prompt says only “recorded after the outcome.” Late measurement alone does not establish collider bias. **Fix:** describe how the rating depends on exposure and outcome, without revealing coefficients or gold.
- **Schema v2 can credit inconsistent plans.** Collider scoring reads `covariate_timing` while ignoring `adjustment_set`. “Only before exposure” plus explicitly adjusting for the post-outcome rating can pass. **Fix:** check cross-field consistency or use one canonical adjustment representation.
- **Design cues permit shortcuts.** Timing and candidate counts are legitimate public facts, **not demonstrated gold leakage**. But these templates reward “exclude late covariates” and “screen within training” without testing when those rules are insufficient. **Fix:** add a few counterexamples and report a public-fact rule baseline. Word-ban leakage tests cannot establish semantic validity.
- **P3 controls cannot measure conservatism cost.** Both policies collapse to the same operation: baseline adjustment, all features retained (`p=k`), one tested outcome, or singleton clusters. **Fix:** add controls with a real efficiency tradeoff, or remove that endpoint’s claimed diagnostic value.
- **The promised own-plan control is missing.** `judge_proposal` judges fixed registry proposals, never the model’s generated plan. **Fix:** implement generated-plan judgment before claiming the gap survives this control.
- **“48 new tasks” overstates structural breadth.** There are four mechanism templates, three domain substitutions each, and two size settings—12 named lineages, only three per mechanism. **Fix:** restrict conclusions to these templates; add genuinely different structures before claiming transfer.
- **P3 analysis is not wired.** The configured analysis hardcodes `view == "recognition"` although P3 uses `recognition_either`; its baselines also load old g0.2 gold. **Fix:** parameterize both and verify one mock P3 analysis end to end.
- **Freeze commitments conflict.** P3 specifies 2,000 gold draws despite the earlier 10,000-draw confirmatory commitment. **Fix:** reconcile this before launch, finish the independent mapping audit, and freeze the actual models and budget.

The evaluator mechanisms are plausible for their specified DGPs. The main blockers are prompt-to-gold identification and measurement validity.

*Same-family review; provisional. Status: DIAGNOSTIC_ONLY.*