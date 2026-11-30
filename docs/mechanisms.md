# Stage-0 mechanism definitions

Each mechanism comes with these pieces:
- **The design fact that decides validity.** It is disclosed in the scenario.
- **A conventional procedure.** This is the default an analyst might reach for. It is invalid under the fault.
- **A reference procedure.** It is valid under both conditions.
- **A matched valid control.** It flips the deciding fact so that the conventional procedure is valid too.
- **An operating characteristic.** The evaluator measures it on fresh draws.
- **A criterion,** declared in `docs/decision_log.md` (2026-11-30).

Code lives in `src/statvalid/procedures/reference/<mechanism>.py`. Scenarios come from `src/statvalid/generators/families.py`: 5 domains × {fault, control} × 2 size regimes per mechanism. Latent parameters are evaluator-only.

| mechanism | deciding fact (fault / control) | conventional | reference | operating characteristic and criterion | DGP (evaluator only) |
|---|---|---|---|---|---|
| multiplicity | k outcomes, any significant one counts / k measured but one registered primary | test each at .05 | Holm (Bonferroni also valid) | FWER under the global null ≤ .07 | k independent null p-values (k = 1 under the control) |
| optional stopping | results can be inspected after every batch / all data arrive once | stop at the first p < .05 | one test at the planned maximum n | type-I error ≤ .07 | Gaussian z-test with looks every batch (one look under the control) |
| dependence | units measured within sampled clusters / one unit per cluster | i.i.d. SE, normal interval | interval on cluster means, t with G−1 df | coverage of the mean ≥ .93 | random-intercept model, ICC .1–.2 (0 under the control) |
| forecasting leakage | a second column is published after the forecast period / is known before it | regress on every recorded column | only columns known at forecast time | mean relative optimism, (prospective − reported MSE) / prospective MSE, ≤ .10 | y = βx + e; w = y + noise. Prospective rows impute an unavailable w by its training mean |
| model selection | M candidates compared, one published / one model fixed in advance | pick and report the best test score | pick on validation, report on untouched test | mean optimism (reported − true accuracy of the chosen model) ≤ .01 | independent binomial accuracies per model and set (M = 1 under the control) |
| confounding | observational, Z drives both exposure and outcome / exposure randomised | regress Y on X alone | regress Y on X and Z | coverage of τ ≥ .93 | Z → X (γ), Z → Y (δ), X → Y (τ); γ = 0 under the control |

## Known simplifications (Stage 0)

These are deliberate and documented. They will be revisited in Stage 2 (independent generator audit).

- **Multiplicity:** the p-values are independent. Correlated outcomes make unadjusted testing less inflated, but it is still invalid at these k.
- **Model selection:** each model's accuracy on each set is an independent binomial. Real models are correlated on the same items, which shrinks the optimism without removing it.
- **Dependence:** only clustering is covered. Serial dependence (HAC) is a Stage-2 extension.
- **Leakage:** the only leak is a covariate published after the forecast period. Preprocessing fitted on the test set is a Stage-2 extension.
- **Estimand changes:** none of the six mechanisms changes the estimand or tests identification and abstention yet. Collider and identification families come in Stage 2.

## What "valid" means here

A task's gold is the set of registry procedures whose operating characteristic meets the criterion on the evaluator's draws (`statvalid.runner.gold_for`). A procedure is ambiguous when its estimate lies within 2 Monte Carlo s.e. of the threshold. A task is mechanically resolvable when no procedure is ambiguous and at least one is valid. Unresolvable tasks are excluded from scoring and listed, never re-drawn after the fact.

## Known limitations of the scoring (novelty check, 2026-11-30)

- **Validity, not conservatism.** Generation and repair are scored on validity alone. Always choosing the reference procedure passes both fault and control tasks, so the matched controls catch blanket conservatism only in the recognition view. A cost-of-conservatism endpoint will be declared before any model run: unnecessary change in repair on controls, plus power or efficiency loss where a control makes the reference costly. Stage 2 adds such controls.
- **Constrained generation.** The generation view is constrained selection from an enumerated typed schema, scored on the mechanism's field. A gap measured here is not evidence about unrestricted analysis generation; that needs the free-text or sandboxed-code condition.
