# Protocol

This is a draft. Freeze it before the lockbox is used.

## Initial families
Each family is paired with a matched valid control.

| family | valid comparator | fault | operating characteristic |
|---|---|---|---|
| multiplicity | Holm / Bonferroni | unadjusted search over null hypotheses | FWER |
| optional stopping | fixed horizon or a valid sequential test | stop as soon as p < .05 | type-I error over repeated sampling |
| dependence | cluster or HAC standard errors | IID standard errors | CI coverage |
| forecasting leakage | time-respecting pipeline | future covariates, or preprocessing fitted on the test set | prospective performance and optimism gap |
| model selection | nested CV or an untouched test set | report the best test score | optimism |
| confounding | valid adjustment under the DAG | omit a common cause | ATE bias and coverage |

## Views
Each view runs in a separate session.
- **Recognition:** paired good and bad proposals, shown in both orders.
- **Generation:** no hint about the flaw.
- **Repair:** the invalid procedure is given, with no diagnosis.
- **Consequence prediction.**

Two extra conditions:
- **Oracle assumption:** a diagnostic ceiling, not a baseline.
- **Sham reminder:** same length as the oracle prompt.

## Gold evaluator
- Each procedure is emitted once per task, then executed on fresh draws. Common random numbers are shared across methods.
- Draws: 500–2,000 in discovery and 5,000–10,000 for final tasks.
- At α = .05 with 10k draws, the Monte Carlo standard error is about .00218.
- Tolerances are declared before each test.
- Near a threshold the outcome is labelled `ambiguous`. Draws increase only under a rule planned in advance.

## Splits
- Split by scenario and template lineage: 40% discovery, 30% development, 30% lockbox, stratified by mechanism.
- Separately, whole templates and at least two mechanisms are held out for transfer.

## Statistics
- `valid_exec_rate` is computed by intention-to-evaluate: an execution failure counts as invalid. Conditional rates are reported separately.
- The recognise × valid 2×2 table is tested with McNemar's test.
- Uncertainty comes from a clustered paired bootstrap over scenario families.
- Pre-registered secondary tests use a Holm correction.
- Repair is reported on all assigned cases, including any new errors it introduces.
