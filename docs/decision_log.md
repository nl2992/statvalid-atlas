# Decision log

Entries are dated. Record each threshold **before** the run it governs.

- 2026-11-28: Repo scaffolded from docs/spec.md. No thresholds are frozen yet; the go/no-go values in PLAN.md are provisional.
- 2026-11-30: **Stage-0 gold criteria**, declared before the first gold-validation run. They live in each mechanism module's `CRITERION`, in `src/statvalid/procedures/reference/`.
  - Type-I / FWER (multiplicity, optional stopping): valid if the rate is ≤ .05 + .02.
  - Coverage (dependence, confounding): valid if the coverage of the nominal 95% interval is ≥ .95 − .02.
  - Forecasting leakage: valid if the mean relative optimism, (prospective MSE − reported MSE) / prospective MSE, is ≤ .10.
  - Model selection: valid if the mean optimism (reported − true accuracy of the chosen model) is ≤ .01.
  - Ambiguous if the value is within 2 Monte Carlo s.e. of the threshold. Ambiguous tasks are excluded from scoring and logged; draws are never raised after the fact.
  - Discovery draws: 2,000 per (task, procedure), with common random numbers across procedures via `Truth.eval_seed`.
  - Gate (spec §9 Stage 1): ≥ 90% of generated tasks must be mechanically resolvable, i.e. have no ambiguous procedure and at least one valid one.
  - Design expectation, stated in advance: under every `fault` family the conventional procedure is invalid and the reference is valid; under every `valid_control` family both are valid. Any family that violates this is a generator defect, to be fixed and logged, not dropped silently.
- 2026-11-30: **First gold validation** (evaluator only; no model was called).
  - Generator g0.1 (`artifacts/tables/gold-g0.1-2000.csv`): gate PASS with 116/120 resolvable. The smoke test then found duplicated scenarios (multiplicity controls, dependence controls), so g0.1 is superseded.
  - Generator g0.2 (`artifacts/tables/gold-g0.2-2000.csv`): **gate PASS, 115/120 (95.8%) resolvable.**
  - Every conventional procedure is invalid under its fault and valid under its control.
  - All 7 non-matching cells are *ambiguous* valid procedures, i.e. estimates within 2 s.e. of the threshold. Per the declared rule they are excluded, not re-drawn: multiplicity-psychology-fault-0, optional_stopping-education-valid_control-0, dependence-ecology-valid_control-1, dependence-survey-fault-0, confounding-agronomy-valid_control-1.
  - With a ±.02 tolerance and 2,000 draws, a procedure exactly at nominal is ambiguous about 3% of the time. **Planned now, before any model run:** P0 keeps 2,000 draws and excludes ambiguous tasks. The confirmatory stage uses 10,000 draws for every shortlisted task, regardless of the P0 verdict (spec §5).
- 2026-11-30: Stage-0 code is in place:
  - reference procedures and criteria for all six mechanisms;
  - registry; task schema with a shared typed plan; generator (5 domains × fault/control × 2 sizes); four views with counterbalanced recognition;
  - parser and scorer (intention-to-evaluate); mock providers; cached runner;
  - 143 tests: reference properties, leakage (no truth in prompts or IDs, a condition-independent prompt skeleton, unique scenarios), and a mock end-to-end smoke.
- 2026-11-30: **Literature matrix filled** (docs/novelty_matrix.md). The novelty boundary is narrowed. H1 is framed as the generator–discriminator gap for statistical validity: same model, paired views, operating-characteristic gold, matched valid controls.
  - Not claimed: the pitfalls (Luo et al.), the causal-task machinery (CausalDS), or the paired-recognition protocol (Tampered ML).
  - Before H1 is frozen, a dated novelty search for 2026 work on paired recognition/generation of statistical procedures is still needed.
- 2026-11-30: **Novelty check** (ARIS; Codex `gpt-6-astra` at effort high; docs/novelty_check_2026-11-30.md). H1 PROCEED (6/10); H3 PROCEED WITH CAUTION (4/10, because of LeakBench's checker and repair).
  - New related work: FaultyScience (a same-model know–act gap, not statistical); Inference after coding agents; the return-predictability study; Fisher-R1 / P-Bench; LeakBench; Beyond Accuracy; Many AI analysts; SoundnessBench.
  - Two corrections accepted:
    1. The matched controls penalise conservatism only in recognition. The earlier claim covering generation is withdrawn, and a cost-of-conservatism endpoint will be declared before any model run.
    2. The generation view is constrained selection from a typed schema and is described that way.
- 2026-11-30: **Endpoints declared before any model run.** These are the fixes from the novelty check.
  - **Primary, unchanged:** `valid_exec`. The chosen procedure is in the task's gold-valid set.
  - **Secondary, efficiency:** `efficient_exec`. The chosen procedure is valid *and* within tolerance of the most efficient valid procedure on the mechanism's efficiency measure, computed on the same evaluator draws:
    - multiplicity: power to reject the one true effect, z = 2.8. Higher is better; tolerance −.02 absolute.
    - dependence and confounding: mean CI half-width. Lower is better; tolerance +5% relative.
    - leakage: prospective MSE. Lower is better; +5%.
    - model selection: RMSE of the reported accuracy against the truth. Lower is better; +5%.
    - optional stopping: no efficiency measure, so every valid procedure counts as efficient.
  - **Secondary, cost of conservatism:** on valid-control tasks, the rate at which a valid but inefficient procedure is chosen. In repair, `unnecessary_change` means the conventional plan was efficient-valid and the returned one is not.
  - **Evaluator e0.2, model-selection change:** when only one model is evaluated, "report on the test set" can use all 2n labelled items, while "select on validation" spends half of them on selection. So the reference is costly under that control (RMSE ratio about √2). Under the fault, best-on-test with 2n items stays invalid; checked by gold validation before any model run.
  - **New view, `free_generation`:** an unconstrained free-text plan with no options listed. It is mapped to the typed schema by a separate, logged extraction call. The extractor model and its prompt are recorded, "unclear" counts as not valid (intention-to-evaluate), and a human audit of extraction is planned before any claim. The old `generation` view is renamed `constrained_generation` and described as constrained selection.
- 2026-11-30: **Evaluator e0.2 gold validation** (`artifacts/tables/gold-g0.2-e0.2-2000.csv`; no model called). Gate PASS, 115/120, with the same 5 ambiguous exclusions as e0.1.
  - Best-on-test stays invalid under the fault with 2n items: optimism .017–.020, against a threshold of .01.
  - The efficiency endpoint is active: the reference is inefficient in 10 leakage and 10 model-selection controls, and the conventional procedure is inefficient in 9 confounding controls.
  - 145 tests pass. The smoke test confirms the predicted pattern: the careful mock is inefficient exactly on the leakage and model-selection controls, and the naive mock exactly on the confounding controls.
- 2026-11-30: **Stage-1 setup** (user-approved downloads). Ollama 0.40.19 installed via winget. `llama3.2:3b` (Q4_K_M, digest `a80c4f17…`) pulled and benchmarked: `artifacts/tables/bench-20261130-llama3.2_3b.csv`, timings and parse rates only, correctness not computed.
  - Results: median 1.8 s per call, p90 3.3 s, about 98 tokens/s, 1 of 30 truncated at 512 tokens, 97% parse, 100% extraction parse.
  - `phi4-mini:latest` is still pulling. `qwen3.5:4b` is held because of disk space (C: would drop to about 1.9 GB free).
  - Open decision before P0: the call cap. The pilot needs 2,520 calls (120 families × 7 × 3 models) against the spec's 2,000. Recommendation: (a) raise the cap, since local inference costs nothing. To be logged before P0 runs.
- 2026-11-30: **P0 call cap raised** (user decision), declared before any P0 call.
  - New cap: 2,600 LLM calls. Spec §6 set 2,000; the pilot as built needs 2,520 (120 families × 7 calls × 3 models).
  - The 7 calls per family are: recognition × 2 orders, constrained generation, free generation, extraction of the free plan, repair, consequence.
  - Reason: inference is local (Ollama) and costs nothing. The cap guards against unplanned runs, not spending.
  - Unchanged: one call per (task, view, variant, model); retries only for infrastructure failures; the 5 ambiguous families stay excluded from scoring but are still called and logged.
- 2026-12-01: `phi4-mini:latest` (Q4_K_M, digest `78fad5d1…`, MIT) pulled; the first attempt failed on a connection reset and was resumed. Benchmark `artifacts/tables/bench-20261201-phi4-mini_latest.csv`: median 1.9 s per call, p90 2.9 s, about 80 tokens/s, 1 of 30 truncated, 100% parse, 100% extraction parse. Free disk is now 5.2 GB, so `qwen3.5:4b` stays held.
- 2026-12-03: **P1 pilot frozen** (`configs/pilot/p1.yaml`, run id `p1-1299132d`, declared before any P1 model call). Protocol: `statvalid_pilot_v1`.
  - Scope: all 120 g0.2 instances (30 lineages) x 2 installed models (llama3.2:3b, phi4-mini:latest; qwen3.5:4b is not installed) x 7 calls = 1,680 planned; **hard cap 1,760 attempts** (all attempts count, including errors, extractor calls, smoke and resumed runs; one date-free ledger). No semantic retries.
  - Extractor: one frozen shared extractor, phi4-mini (prompt x0.2). It shares weights with an evaluated model, so phi's own free-text mapping is not independent; the human mapping audit and the G1 sensitivity bounds carry that. Prompt hash is pinned in the config.
  - Pre-launch checks: G0 per mechanism from the existing gold: min 0.90 (dependence 18/20), so the gate is met exactly; recognition prompts offer "both" and "neither". Gates G0-G2 are in `src/statvalid/gates.py`.
  - Review: the Codex MCP / `codex` CLI is not available in this session, so the pre-launch review was done by the advisor model (Opus), **not ARIS/Codex 6.1**. It caught that run ids contained the date and smoke runs used a separate ledger (resumes would reset the cap); both fixed before launch.
  - Pilot is exploratory: no confirmatory claims; any hypothesis chosen from it needs new lineages.
- 2026-12-03: **P1 smoke (12 tasks, 2 per mechanism, 168 calls, 0 errors; counted against the 1,760 cap).** Found a scoring bug before the full run: the phi4-mini extractor frequently returns the six plan fields without the wrapping `{"plan": ...}`, which was scored `extraction_failure` (16 of 24). Fixed in `scoring._plan_of` (accepts the flat format; content is never repaired; prompts and config hash unchanged) and re-scored from the cache with no new calls. After the fix the free-generation mapping statuses were specified_supported 6, specified_invalid 14, unsupported_procedure 4, and no contradictory, underspecified or extraction_failure. The unsupported cases are off-schema values such as "standard errors"; these are what the human audit must examine. Smoke numbers are not analysed scientifically.
- 2026-12-03: **Pre-launch review by Codex 6.1 medium** (`docs/reviews/2026-12-03_p1_prelaunch_codex.md`, via local codex.exe, read-only; the earlier advisor review was Opus). Scoring-side fixes (no prompts/config changed; the running pilot is re-scored from its cache afterwards, no new calls):
  1. Confounding: an adjustment list is `adjust_common_causes` only if it equals {common cause}; empty is `unadjusted`; any other non-empty set (extras, or missing cause) is `unsupported_procedure` rather than silently mapped.
  2. Malformed field types (lists/dicts/numbers) are `unsupported_procedure` instead of raising, so a cached bad response cannot stall resume.
  3. G1 now needs adjudicated labels and extractor-vs-adjudicated agreement >= 0.95, not only annotator agreement.
  Accepted, not fixed: an attempt interrupted by process death mid-call is not counted on resume (single operator; the 1,760 cap has 80 slack).
  Operational: one phi4-mini extractor call timed out twice (300 s) while other local jobs held the GPU; resumed via the ledger (each failed attempt counts).
- 2026-12-03: **Scoring v2 after Codex 6.1 medium round 1** (`docs/reviews/2026-12-03_round1_codex.md`, rated 4/10; self-applied idea-evaluator also 4/10). Changes, none touching prompts or the frozen config, no new model calls: bare-string adjustment sets read as lists (format tolerance); status counts now use the same eligibility as the estimates; added single-order recognition diagnostics and a fault-only block (equal-cell macro vs pooled labelled). v1 outputs preserved. Known and deferred: the leakage `forecast_time_features` efficiency evaluation uses only x even when w is available (affects efficiency, not validity; fix needs an evaluator version bump). Claims language narrowed to "validity of the mapped mechanism-specific registry choice".
- 2026-12-03: **P1 human audit sheet prepared** (`scripts/make_audit_sheet.py`; 120 outputs, 5 per mechanism x condition x model, seeded; sheet `artifacts/audit/p1_audit_sheet.csv` shows only the study and the plan text; the key with model/extractor labels stays in the gitignored run folder and must not go to annotators). Two annotators fill `ann1`/`ann2`; adjudicated labels are needed for G1 (extractor-vs-adjudicated agreement). Not yet done: this requires humans.
- 2026-12-03: **P2 qwen3.5:4b completed** (run `p2-qwen3.5_4b-ae428fb0`, 840 calls, cap 880; GPU had been held by another project's job, so the waiter now waits for >= 5.5 GB free and runs a 1-call preflight; thinking is disabled for models that report the capability, recorded as `:nothink` in the model id). `gemma3:4b`, `smollm3:3b`, `qwen2.5:3b` still downloading on a ~220 KB/s link; they run one at a time as installed.
- 2026-12-03: **Deferred fix, queued for after all P2 runs:** leakage `forecast_time_features` ignores w even in controls where w is available at forecast time, so the availability-respecting policy is mis-priced for efficiency (validity unaffected). Fixing it is an evaluator change (e0.3), which would break the frozen e0.2 configs of runs in flight, so it goes into the P3 freeze with a regenerated gold table; P1/P2 efficiency numbers for leakage controls are to be read with this caveat. Tooling added now: baselines computed in code (`analysis.baselines`), pooled multi-table analysis (`scripts/analyse_pilot.py A.csv B.csv`).

## 2026-12-03 — Evaluator e0.3 added as opt-in version (P3 piece 1)
- Leakage `forecast_time_features` now has an e0.3 path that uses [x, w] when w is available at forecast time; e0.2 stays the default, so frozen p1/p2 configs and gold tables reproduce unchanged. Other mechanisms ignore `version`.
- `registry.evaluate(..., version=)` and `runner.gold_for(..., version=)` expose it; EVALUATOR_NEXT = "e0.3". Tests: tests/unit/test_evaluator_e03.py (e0.2 unchanged, e0.3 matches all_recorded_features when w is available, identical when w is unavailable).
- Still to build for P3: g0.3 structural lineages, own-plan judgment and "both"-aware views, fault-only primary endpoint wiring, p3 config. No model calls made.

## 2026-12-04 — P3 judgment views added (P3 piece 3)
- `rendering.P3_VIEWS = ["recognition_either", "judge_proposal"]`: recognition_either asks for per-proposal validity (true/false each) with an explicit "either, both or neither" statement, which addresses the R=0-on-controls interface confound (no model answered "both"); judge_proposal shows one proposal per prompt. `VIEWS` is unchanged, so frozen p1/p2 prompts and hashes are untouched. Scoring for these views and the P3 config are still to do. No model calls. Tests: tests/unit/test_p3_views.py.
- Scoring for the P3 views added (scoring.score): recognition_either correct iff both booleans match gold validity of each proposal; judge_proposal correct iff boolean matches gold validity of the shown proposal; non-boolean or unparseable = incorrect. Frozen-view scoring unchanged. Still to do: P3 config, runner wiring, g0.3 lineages, fault-only primary endpoint.
- 2026-12-04: analysis.summarise now reports a lineage-clustered bootstrap CI for the fault-only block (candidate delta_F for P3). Frozen primary (all conditions) unchanged. Test added.

## 2026-12-04 — g0.3-structural lineages (P3 piece 2, first half)
- New `generators/structural.py` (separate from g0.2; frozen task ids/gold untouched): 24 tasks, 6 lineages. (a) multiplicity with correlated outcomes (latent rho 0.8/0.5; the text says the outcomes measure one underlying trait): unadjusted FWER 0.16/0.42 (invalid), Holm 0.02/0.04 (valid), control 0.05. (b) dependence with unequal cluster sizes (4–40 and 3–25 per cluster): iid coverage 0.62/0.78 (invalid), cluster-t 0.95 (valid), control 0.95.
- Evaluator extended with optional latent keys (`rho` in multiplicity, `sizes` in dependence); without them the old code path and rng stream run, tested identical. Gold for these tasks is simulated, not asserted.
- Not yet built: confounding (collider/mediator) and leakage (preprocessing leak) structural lineages, which need new evaluator logic; a P3 config and runner wiring. 24 tasks / 6 lineages is a development set, to be authored-reviewed by a human before freezing.
- 2026-12-04: `runner.run` accepts `pairs`, `views` and `evaluator_version` (defaults reproduce p1/p2 exactly; full suite unchanged). Two-variant views = recognition, recognition_either, judge_proposal. `configs/pilot/p3-skeleton.yaml` records the intended P3 design as an explicit NOT-FROZEN skeleton (extractor, models, caps TBD); nothing may be run from it. Mock provider does not yet answer the P3 views, so the runner test checks plumbing only.
- 2026-12-04: MockProvider answers the P3 judgment views (careful = conventional invalid, reference valid; naive = all valid). On resolvable-gold faults the careful mock scores 1.0 on both views, confirming scoring end to end; on valid controls it is wrong by design. Deferred (decision): structural confounding (collider/mediator) and leakage (preprocessing) lineages need a NEW registry procedure (e.g. adjust_all_covariates), which would change every proposal block and invalidate the frozen prompt hash. Do this only as a deliberate registry v2 at the P3 freeze, not piecemeal.

## 2026-12-04: registry v2 (additive): collider adjustment and pre-split screening

Two new mechanisms, `collider` and `preprocessing`, added as `MECHANISMS_V2` with their own proposal blocks. The six
original mechanisms, their proposal blocks and every frozen p1/p2 prompt hash are untouched (test_v1_untouched).
- `collider`: conditioning on a covariate recorded after the outcome biases the exposure slope (the reverse of
  confounding). Criterion: 95% interval coverage >= 0.93. Control: the covariate is a pre-exposure baseline, so both
  procedures are valid.
- `preprocessing`: screening features on all rows before the split inflates reported test error optimism (mean
  relative optimism <= 10%). Control: nothing to screen (p == k, features fixed from prior literature).
- `generators/structural_v2.py` (g0.3-v2): 24 tasks, 6 lineages. Gold verified by simulation in
  tests/unit/test_structural_v2.py. Still unreviewed by a human; counts toward P3 only after the audit.
- Not yet done: render/score/mock support for the new mechanisms in the runner, and the P3 freeze (prompt hash, caps).

### 2026-12-04: registry v2 wiring: plan schema v2 and scoring

- `PLAN_FIELDS_V2` = the six v1 fields + `covariate_timing` (collider) + `screening_protocol` (preprocessing). Rendering and
  the extractor take `plan_schema="v2"`; the default stays "v1", so frozen p1/p2 prompts and hashes are unchanged.
  A P3 run should use v2 for every task, so the two extra fields do not mark the v2 mechanisms.
- Scoring maps the new fields to registry ids (`FIELD`, `VALUE_TO_PROC`); the mock provider and mock extractor answer them.
  Mock end-to-end: careful scores 1.0, naive 0.0 on fault plans for both mechanisms (tests/unit/test_v2_runner.py). Mock only; no model run yet.

### 2026-12-04: P3 draft config (not frozen)

`configs/pilot/p3-draft.yaml` (from `scripts/draft_p3.py`, replaces the skeleton): 48 confirmatory tasks (24 structural +
24 registry-v2), views recognition_either / judge_proposal / free_generation / constrained_generation, plan schema v2,
evaluator e0.3, 7 calls per task x model (2 + 2 + 2 incl. extraction + 1). Prompt hash (`p3_prompt_hash`) and task digest
pin the exact prompts and gold-relevant latents. Budget placeholder: 48 x 7 x 6 models = 2016 planned, cap planned + 40.
`run_pilot.py` refuses draft configs. Unfrozen until: human review of the 48 tasks, independent extractor chosen, model
list fixed, and a P3 runner that checks the two digests. delta_F is the single primary endpoint; the 30 g0.2 lineages stay exploratory.

### 2026-12-04: round-4 Codex review (4/10) and fixes

Fixed: (1) collider fault text now says the late covariate reflects both what each person received and how they turned out,
so the disclosed facts support the collider DGP (task digest regenerated); (2) collider scoring checks cross-field
consistency: `only_before_exposure` plus adjusting for the late covariate is scored as adjust_all_measured; (3) analysis takes
`rec_view` so P3 can use `recognition_either` (mock end-to-end test); (4) draft gold_draws raised to 10,000 per the
2026-11-30 confirmatory commitment.
Open (design work, not done): own-plan judgment view; controls with a real efficiency trade-off; counterexample tasks where
"exclude late covariates" / "screen within training" are not sufficient; public-fact-rule baseline on the v2 tasks;
baselines loader still reads g0.2 gold; only 12 lineages in the 48 tasks, so conclusions are limited to these templates.

### 2026-12-04: own-plan judgment view (`judge_own_plan`)

Closes the round-4 "own-plan control missing" finding. After a model's free_generation plan, the same model is asked
whether that plan is statistically valid (strict boolean). It is scored against the mapped validity of that same plan
(specified_supported = valid, specified_invalid = invalid); other mapping statuses are not evaluable and are reported, not scored.
Reported: flag_rate_invalid (own invalid plans judged invalid), accept_rate_valid, accuracy, with counts (`own_plan_summary`).
It is descriptive and inherits the mapping uncertainty of G. 1 extra call per task x model (8 per task); the draft config now
plans 48 x 8 x 6 = 2304, cap 2344. Only the template is hashed (the prompt embeds the model's own text).
Still open from round 4: efficiency-trade-off controls, counterexample tasks, public-fact baseline, baselines loader, breadth.

### 2026-12-04: public-fact baseline and cue-matched controls (round-4 follow-up)

`scripts/p3_baselines.py` (e0.3, 2000 draws, artifacts/tables/p3-baselines.json): a four-phrase keyword rule that reads only
the scenario text picks a valid procedure on 100% of the 48 original P3 tasks, as does always-reference. So validity of the
mapped choice alone cannot show anything on these templates; a model matching the cue would score perfectly. Added 6
cue-matched collider controls (`generate_counter`, lineages collider-cue-*): the phrase "recorded after the outcome was
measured" appears but the covariate is a fixed attribute, so adjusting is valid AND more efficient (evaluator latent
`unaffected_late`; adjust_pre_exposure drops any late-recorded covariate). On these, the reference and the keyword rule are valid but
inefficient (efficient rate 0.80 over all 30 controls; the six counter tasks are the 0.20). P3 draft now has 54 tasks,
8 calls, planned 2592, cap 2632. Remaining gap: no cue-matched counterexamples for multiplicity, dependence or preprocessing;
those need new registry procedures (e.g. intersection-union testing) and are not built.

### 2026-12-04: cue-matched multiplicity controls (intersection-union)

6 tasks (`generate_counter_mult`, lineages multiplicity-cue-*): k = 4 or 6 outcomes are tested, but the paper concludes only if
EVERY test reaches significance. Evaluator latent `conclude: "all"`: error = P(falsely rejecting the one true null while the
others are certain rejections), so unadjusted, Holm and Bonferroni are all valid (<= .05); power = P(all k rejected) at z = 2.8,
so unadjusted is the efficient choice (k <= 6 keeps the gap above the 0.02 tolerance; k = 20 would tie). Existing multiplicity
paths are unchanged (test_reference*, test_structural pass). P3 draft: 60 tasks, planned 2880, cap 2920.
Baselines (e0.3, 2000 draws): reference and keyword rule are valid on every task but efficient on 67% of controls (24 of 36);
the conventional default is efficient on all controls. Remaining without counterexamples: dependence, preprocessing, optional stopping.

### 2026-12-05: round-5 Codex review (4/10) and follow-up

Rating unchanged at 4/10 (docs/reviews/2026-12-05_round5_codex.md): no P3 model evidence; the existing runs still fail G2.
Fixed: stale "48 tasks" text in the draft; baseline JSON now records task digest, task count and excluded unresolvable tasks and
is re-run at the draft's 10,000 draws; cue-matched collider controls use plausible fixed attributes (age at enrolment,
prior-year attainment band, years of prior experience) and state in the scenario that earlier work found them strong predictors,
so the efficiency label rests on disclosed facts (task digest changed, draft regenerated).
Predeclared: the cue-matched controls are scored as a separate control-efficiency gate (over-conservatism: reference chosen when it is
valid but not efficient); delta_F stays the primary endpoint and excludes controls. Validity alone is never read as reasoning.
Acknowledged, not fixed: the multiplicity registry text "report every p < .05 as a finding" differs from joint-only reporting in
the intersection-union controls (changing registry text would change the frozen prompt hash); breadth is still template variation
(claims restricted to these templates); own-plan accuracy covers evaluable plans only until the human adjudication across all statuses.
Baselines at 10,000 draws (task digest 76976de1...): always-reference and the keyword rule valid 100%; efficient 24 of 36 controls (67%): the
12 cue-matched controls are the shortfall. Conventional default efficient on all 36 controls, 0% valid on faults.

### 2026-12-05: P3 FROZEN (per-model configs), stronger models added

Frozen at the user's instruction ("freeze, and try stronger models"): `configs/pilot/p3-<model>.yaml` for phi4-mini, qwen3.5:4b, qwen2.5:3b,
gemma3:4b, SmolLM3-3B (Q4 GGUF) and two larger local models, qwen3:8b (Q4_K_M, nothink) and gemma3:12b (Q4_K_M, partly CPU-offloaded on the 8 GB GPU).
All 60 tasks, views recognition_either / judge_proposal / free_generation / constrained_generation / judge_own_plan, plan schema v2,
evaluator e0.3, 10,000 gold draws, greedy decoding, 8 calls per task (480 planned per model, cap 520 per model, no semantic retries).
Prompt hash and task digest are in each config and re-checked by `scripts/run_p3.py`. Extractor: llama3.2:3b (Llama family, no
evaluated model shares its family; `freeze_p3.py` asserts this). The one smoke run (3 tasks, 24 calls, phi4-mini) used the same config and shares its ledger.
Not done and stated in every config: the human mapping audit and an independent human review of the 60 tasks. Results are provisional; G1 stays unmet;
no result may be called confirmatory until the audit. Stronger = 8B and 12B local, still small open models; frontier API models were not used
(a DeepSeek key in the environment is not used without the user confirming which key, per the standing budget rule).
Primary endpoint: delta_F on recognition_either. Control-efficiency and own-plan results are secondary, descriptive.

### 2026-12-05: P3 run order revised; gemma3:12b dropped (stated revision, no result seen)

The first qwen3:8b calls took about 60 s each (model 16% on CPU on the 8 GB card shared with the desktop): 480 calls would take about
8 h, and gemma3:12b (8.2 GB) would be slower still. No P3 result had been analysed. Revision: run the five small models first
(same configs), qwen3:8b last (it resumes its 26-call ledger), and drop gemma3:12b from P3 as infeasible on this hardware.
Its frozen config stays in the repo, unrun, so the omission is visible. Caps are unchanged (520 attempts per model).

### 2026-12-05 20:00: P3 transport-error handling (stated, predeclared in the config's retry policy)

Ollama socket timeouts (300 s) killed the qwen3.5:4b run at call 412 and the next three runs within their first calls (one error
line each, kept in the ledgers). No result was analysed from these partial runs. `run_p3_all.sh` now resumes a run from its
append-only ledger after a transport error, at most 4 tries per model; errors count toward the 520 cap, nothing is regenerated
(cached outputs are reused, so no output is ever resampled) and there are no semantic retries. phi4-mini is re-run only to re-write its table from the ledger.

## 2026-12-06: SmolLM3 run stalled on extractor timeouts; retry after qwen3:8b
SmolLM3 (`p3-hf.co_ggml-org_SmolLM3-3B-GGUF_Q4_K_M`) used all 4 predeclared resume tries: 330 attempts in the ledger (285 SmolLM3 ok, 40 extractor ok, 5 extractor errors), no table. The 5 errors are llama3.2:3b socket timeouts on 5 different prompts (not one deterministic prompt); llama3.2:3b answered normally afterwards, so this looks like Ollama stalling while swapping between the two models. Errors count toward the cap of 520 (190 attempts left, 150 needed). Plan: leave qwen3:8b running; afterwards rerun SmolLM3 once more from its ledger via `scripts/run_p3.py` (transport retry, same frozen config; no config change). If it stalls again, report SmolLM3 as not completed rather than patching.

## 2026-12-06: Round 6 review (5/10) and analysis changes
Codex 6.1 medium round 6: 5/10 (docs/reviews/2026-12-06_round6_codex.md), up from 4. Changes made without model calls: own-plan summary now reports a confusion table with missing answers, majority-class rate and balanced accuracy; fault-only summary reports mapping-sensitivity delta (G_hi); `analyse_p3.py` gates use the fault-only endpoint (analysis-code change, not a change to the frozen run configs or prompts); results.md has a corrections section superseding earlier wrong claims (flag-everything explanation, gemma3:4b judge, only-positive-model). qwen3:8b completed on a manual resume from its ledger after four automatic tries failed on socket timeouts; configs unchanged. Open (need humans or new tasks): adjudicated mapping audit across all statuses, review of the six multiplicity controls and wording, mechanism-level reporting with template coverage, independently authored cue-counterbalanced structures.
