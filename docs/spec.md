# Paper 5 — StatValid Atlas

**Repository setup and research execution specification** | 28 November 2026

Working title: **Correct Code, Invalid Science: Measuring and Repairing the Statistical Validity Gap in Language Models**

Target: ACL 2027 main (Findings fallback); scientific reasoning, language models, evaluation. Status: proposed, no empirical claims yet. Repository name: `statvalid-atlas`. Budget: one GPU; CPU-first simulation, cached LLM outputs. This is a build specification, not an implemented repository. All targets below are internal gates, not acceptance criteria.

## 1. Research contract

The unit of study is a language model's translation of a natural-language research question into a statistical procedure and a warranted conclusion. Test whether models that can identify a violated assumption in an explicit critique task nevertheless recommend or execute a procedure that violates that same assumption in an independently presented task. Test whether exposing the correct assumption or a machine-readable specification repairs downstream error, at matched inference budgets.

Primary endpoint: proportion of task families for which a model-generated executable procedure meets a predeclared statistical validity criterion (e.g. controls type-I error, achieves coverage, or produces the correct identified estimand) on independently generated evaluation draws. Secondary endpoints: detection/localization, distortion prediction, repair, valid-control damage, runtime/cost, refusal/identifiability accuracy. Do not make correctness of code or judge agreement the primary endpoint.

**Candidate claims (not results):** (H1) recognition and execution dissociate; (H2) failures respond differently to assumption, data and execution interventions; (H3) a claim-conditioned contract checker improves validity compared with budget-matched critique and tool use. The main contribution can be a strong replicated diagnostic result even if the proposed checker fails; do not promise SOTA.

## 2. Literature, competitors, and novelty audit

| Paper / source | What it establishes | Required response |
|---|---|---|
| [Ebadian et al., Tampered ML, EMNLP 2026](https://aclanthology.org/2026.emnlp-main.1536/) | 1,858 paired designs; 77.9% best reported both-order accuracy; estimated valid-item fraction 86% (81–91% CI). Discussion p. 9 in PDF (printed 35066) distinguishes discrimination from generation and notes some flaws require execution to adjudicate. | Reproduce public evaluation protocol; use paired orders, then test independently generated procedures with executable ground truth. |
| [Luo et al., The more you automate, the less you see, PNAS 2026](https://pmc.ncbi.nlm.nih.gov/articles/PMC13663820/) | Four pitfalls: benchmark selection, leakage, metric misuse, post-hoc selection; two AI scientist systems in a controlled task. Limitations explicitly discuss bespoke auditing and broader latent failures. | Compare log/code-aware forensic prompts and extend to inferential operating characteristics, repair and unseen mechanisms. Do not claim discovery of the four pitfalls. |
| [Shi et al., SDABench, July 2026 preprint](https://arxiv.org/abs/2607.11079) | 527 real and 6,000 synthetic instances across six scientific capabilities; five-stage failure analysis. | Compare its diagnosis granularity; test execution consequences rather than another stage taxonomy. |
| [Leban et al., CausalDS, July 2026 preprint](https://arxiv.org/abs/2607.08093), [code](https://github.com/andleb/causalds), [data](https://huggingface.co/datasets/andleb/causalds) | SCM-generated tabular scenes and language stories for agent causal analysis, coding and abstention. | Essential causal subset competitor; do not claim SCM-generated causal tasks as novel. Restrict main novelty to cross-mechanism recognition–execution gap and repair. |
| [Zhu et al., StatABench, June 2026](https://arxiv.org/abs/2606.22977), [code](https://github.com/youxin01/StatABench) | 404 closed and 30 open tasks; 68.6% best reported closed score. Open tasks use validated LLM judge. | Tool-grounded statistical analysis benchmark; assess cross-benchmark transfer, not directly compare incomparable scores. |
| [StatQA, NeurIPS 2024](https://statqa.github.io/) | 11,623 examples; assesses statistical method applicability, not just selection. | Reproduce a stratified applicability subset; compare domain-knowledge prompting. |
| [QRData, ACL Findings 2024](https://aclanthology.org/2024.findings-acl.548/) | Real-data quantitative reasoning; CoT, program reasoning, ReAct and code interpreter baselines. | Required real-data transfer and program-aided reasoning baselines. |
| [StatLLM, Scientific Data 2026](https://doi.org/10.1038/s41597-026-06731-4), [Zenodo](https://doi.org/10.5281/zenodo.17903275) | 207 statistical coding tasks with human evaluations; CC BY 4.0 dataset. | External coding/interpretation checks. |
| [SPOT, 2025 preprint](https://arxiv.org/abs/2505.11855), [data](https://huggingface.co/datasets/amphora/SPOT) | Real paper error detection, including methodological flaws. | Optional real-paper transfer, not executable gold unless independently reconstructed. |
| [Reproducible LLM-assisted scientific analyses, 2026](https://pmc.ncbi.nlm.nih.gov/articles/PMC13576654/) | Preserve model outputs, artifacts and model versions; separate model from deterministic analysis where possible. | Adopt in infrastructure. |

**Novelty boundary:** No claim that statistical assumption reasoning, counterfactual datasets, SCMs, procedural audits or tool-assisted analysis are new. The strongest candidate is a controlled, cross-mechanism, paired evaluation linking *recognition, generated procedure, operating characteristics and repair*, with a structured assumption checker. Before implementation, read each closest paper and its appendices, record exact protocol, release status, overlap and potential disqualifiers in `docs/novelty_matrix.md`. Tampered ML only releases a public subset; remaining items require request and use is restricted; never train on it or republish its items. Other assets require license verification. The full CausalDS PDF was not retrievable during this research pass; read it before freezing causal tasks.

## 3. Repo layout

```text
statvalid-atlas/
  AGENTS.md                    # engineering contract and prohibitions
  README.md                    # problem, status, installation, results index
  pyproject.toml
  uv.lock
  Makefile
  .gitignore
  configs/{smoke,pilot,confirm,external}/
  docs/{charter,novelty_matrix,protocol,decision_log,results}.md
  docs/references.bib
  data/{manifests,public,generated,private_truth}/
  src/statvalid/
    schemas.py                 # frozen task / output / verdict types
    generators/{inference,causal,forecasting,selection}/
    rendering.py               # independent natural-language views
    procedures/{registry,reference,invalid}/
    scoring/{operating_characteristics,recognition,repair}/
    methods/{direct,cot,critique,tool,contract_checker}/
    providers/{base,local,api,mock}/
    sandbox.py                 # untrusted code, no network
    cache.py
    runner.py
    statistics.py
    cli.py
  scripts/{fetch_data,freeze_split,validate_gold,run_pilot,run_confirm,report}.py
  tests/{unit,property,integration,leakage}/
  artifacts/{runs,tables,figures}/
  paper/{main.tex,references.bib,sections,figures}/
```

Bootstrap (POSIX shell, run in a new local directory; commands below only initialize environment, no source files are provided):

```bash
mkdir statvalid-atlas && cd statvalid-atlas
git init
uv init --package --python 3.11
uv add numpy scipy pandas pyarrow pydantic pyyaml typer statsmodels scikit-learn matplotlib
uv add --dev pytest hypothesis ruff
uv sync
```

Add optional inference adapters only when needed (e.g. OpenAI-compatible client or separate vLLM environment matched to hardware). Pin model checkpoint IDs, quantization, tokenizer, decoding, package versions, seeds and platform. Use local secrets, never commit API keys or raw restricted benchmarks. Store generated data via deterministic manifests rather than committing large tables. All CLI examples later are **interfaces to implement**, not commands that work today.

## 4. Data contract and task generator

Every base family has a versioned `family_id`, mechanism, natural-language research question, target estimand, observed variables, availability clock, data-generating assumptions known to the model, latent evaluator-only parameters, sample-size regime, seed, reference procedure(s), deliberately invalid candidate(s), nonidentifiable flag, primary metric and threshold. Separate what is disclosed to the model from simulator truth. No metadata leakage in prompt, IDs, filenames, formatting or tool response. Render equivalent variants from independent templates and human-review a stratified sample.

A procedure is a typed object: estimand, design, estimator, preprocessing, conditioning variables, split, stopping/selection rule, uncertainty method, interpretation, required assumptions. Models can select registry primitives or generate code in a sandbox; compare both under explicit separate conditions. No arbitrary executable code in the default pilot. Allow multiple valid procedures. Distinguish invalid, valid, not identifiable, insufficient assumptions and execution error. A model that properly refuses an unidentified causal effect is correct, not a failure.

| Family | Valid comparator | Fault injection | Operating characteristic |
|---|---|---|---|
| Multiplicity | Holm/Bonferroni or appropriate global test | Unadjusted search over nulls | Familywise type-I error |
| Optional stopping | Fixed precommitted horizon or valid sequential test | Stop at ordinary p < .05 | Repeated-sampling type-I error |
| Dependence | Cluster/block or appropriate HAC inference | IID SE on clustered/serial data | Interval coverage |
| Forecasting leakage | Time-respecting pipeline fitted on training only | Future covariate or fit preprocessing on test | True prospective performance and optimism gap |
| Model selection | Nested validation or untouched test | Choose/report best test score | Performance optimism |
| Confounding | Valid adjustment under specified DAG | Omit common cause | ATE bias/coverage |
| Collider | Valid adjustment set | Condition on collider | Bias/coverage |
| Identification | State nonidentifiability or bounds | Unwarranted point estimate | Correct identification/abstention |
| Missingness | Appropriate method under stated MAR/MCAR | Complete-case in selected MNAR regime | Bias; nonidentifiability where appropriate |
| Heterogeneous effects | Target-population standardization | Wrong population weights | Estimand error |
| Heavy tails | Appropriate robust target/method | Unsupported nominal interval | Coverage under named DGP |
| Metric mismatch | Prespecified task utility | Optimize unrelated surrogate | Held-out decision regret |

Initial six families: multiplicity, optional stopping, dependence, leakage, model selection, confounding. Expand only after validated tests. Include matched valid controls (e.g. randomized split when IID target permits; preplanned single tests; justified covariate conditioning). Use mechanism-specific severity levels, not universal directional claims. Counterfactual changes can flip validity, preserve it, or render the question unidentified. Reject ambiguous gold; maintain exclusion ledger before scoring models.

## 5. Gold evaluator and numerical validity

Separate model inference from simulation: a model emits a procedure once per task; run the **same** procedure against fresh independent datasets using common random numbers across methods. Do not hand the true DGP seed or outcomes to the model. Gold reference must be independently checked against analytic cases (e.g. independent null multiplicity formula 1−(1−alpha)^k), known causal effects and simulation. Validate type-I/coverage before LLM runs. Thresholds depend on criterion; example nominal alpha=.05 tolerance=.02 (declare before test). At 10,000 independent replications MC SE near .05 is ~.00218, calculated as sqrt(.05*.95/10000). Near thresholds report ambiguous / increase replications by a preplanned rule, not post-hoc until favorable. Use 500–2,000 draws in discovery, 5,000–10,000 for final shortlisted tasks as affordable; vectorize CPU simulations. Do not treat replicate draws as independent LLM tasks.

## 6. Experiment protocol

For each family, build 3–4 independent task views: recognition (paired good/bad proposals, both orders), generation (no flaw hint), repair (given invalid procedure, no diagnosis), consequence prediction (direction/range or not determined). Use separate sessions; no answers from recognition leaked into generation. A randomized oracle-assumption condition is a diagnostic upper bound, not fair production baseline. A sham reminder of equal length tests prompt-length effects. Compare controlled variants with common task IDs and equal token/tool budgets. Counterbalance presentation, prompt style and answer labels. Record raw outputs and parse failures; no resampling selectively.

P0: 6 mechanisms × 20 families × 3 models × 4 views = 1,440 calls; budget cap 2,000 including prompts for controls. Use three small instruction models from distinct available families; choose actual IDs by hardware after benchmarking 30 calls. P1: 12 mechanisms × 50 families × 5 models × 4 views = 12,000 calls before interventions; only run justified conditions. Use at least 4 model families in final if affordable, including a stronger API model on a preregistered subset if access permits. Estimate cost from measured input/output tokens and throughput, not guessed prices. Cache responses keyed by all parameters; retry infrastructure failures only, separately flag refusals and invalid responses.

Split by base scenario/template lineage (not variants): 40% discovery / 30% development / 30% lockbox, stratified by mechanism. Additionally leave out whole templates and at least two mechanisms for transfer (separate from in-domain lockbox). Predefine hypotheses, metric, multiplicity, test and thresholds before lockbox. Freeze generator and evaluator hashes and task manifest. For benchmarks already public, treat as external validation and discuss contamination; no fitting on test sets.

## 7. Baselines and candidate method

B0 deterministic conventional default (e.g. default t-test/OLS) where meaningful; B1 direct structured prompt; B2 matched-budget step-by-step reasoning; B3 domain knowledge checklist (StatQA-style); B4 self-critique/refine; B5 independent critic with equal total tokens; B6 program-of-thought/tool-use (QRData-style); B7 forensic prompt with code/logs (PNAS-inspired); B8 causal agent reference (CausalDS protocol on causal subset); B9 oracle assumption/valid procedure diagnostic ceiling. External leaderboard scores are not direct comparators. Reproduce released implementations where possible; otherwise label `adapted`, document changes, compare on identical inputs. Use equal available evidence, cost or explicit cost–validity frontier.

Candidate **Claim-Conditioned Validity Checker (CCVC)**:
1. Parse claim into typed estimand, design, time availability, sampling/selection, dependence and uncertainty contract.
2. Propose candidate procedure from the same model backbone.
3. Static checker returns violated or unresolved predicates, not true simulation parameters; use observed assumptions only. Distinguish unknown from false.
4. Minimal repair (replace invalid step, ask for missing assumption or refuse point identification) within fixed budget.
5. Execute registry procedure; compare conclusions to claim. Never consult evaluator truth or use empirical final-test calibration as a repair tool.

Variant ladder: C1 simple checklist; C2 typed contract + deterministic validation; C3 counterexample generation against admissible assumed data models; C4 selective repair using uncertainty and consequence estimates. Do not implement C3/C4 until C2 shows signal. Ablate extraction quality (gold contract, model contract), checker, repair, additional tokens and tools. Compare to fixed heuristic and same-backbone unstructured critique. Explicitly test collateral damage on valid procedures.

## 8. Statistics and deliverables

Primary metric `valid_exec_rate` computed at family/model level; for failure-to-execution cases count invalid in intention-to-evaluate, with separate conditional results. Recognition–execution gap: paired difference in correctness; report four-cell table (recognize yes/no × valid procedure yes/no), McNemar for paired binary endpoint where appropriate, clustered paired bootstrap over scenario families with all variants, stratified by mechanism; report per-model and pooled macro average with declared weights. Repair gains on all assigned cases (not only failures), plus conditional recovery and new errors. Report estimated effects, CIs, sample sizes, adjusted p-values (Holm for preregistered secondary comparisons). For pilot selection, report exploratory results without confirmatory p-values. Sensitivity to tolerance, random seeds, format, invalid parses and cost. Human audit 50–100 balanced cases by at least two domain-competent reviewers if available; log disagreement and adjudication, do not claim human validation if absent.

Required tables: benchmark inventory; recognition/generation cross-tab; validity by mechanism and model; failure consequence distributions; paired intervention gains + valid-control damage; external benchmark transfer; cost/latency and sensitivity. Figures: atlas heatmap; recognition vs execution scatter; calibration/coverage vs nominal; repair frontier; ablations. All generated directly from immutable run IDs.

## 9. Phases and gates

| Stage | Deliverables / pass conditions |
|---|---|
| 0 (days 1–2) | Literature matrix, six mechanism definitions, data policy, independent reference tests, mock end-to-end smoke. No gold in prompts. |
| 1 (days 3–5) | 1,440-call pilot or smaller budget; ≥90% of generated tasks have mechanically resolvable gold before evaluation; quantify recognition–execution gap and detect template shortcuts. |
| 2 (days 6–10) | Independent generator audit; expand to ≥8 mechanisms if warranted; compare at least five matched-budget baselines; freeze primary hypothesis. |
| 3 (days 11–18) | CCVC variants + ablations on dev; external dataset adapter (at least QRData/StatQA plus causal comparator); no tuning on lockbox. |
| 4 (days 19–25) | Locked confirmatory run; repeat seeds; paired uncertainty; external transfer; failure cases. |
| 5 (days 26–32) | Manuscript, full reproducibility report, blinded internal review, limitations and release package. |

**Go/no-go (set before final run):** discovery should reveal a practically relevant gap (e.g. ≥10 percentage points between recognition and valid generation in at least two distinct mechanisms/models, not caused by parser/interface artifacts). Main-paper method gate: ≥5 pp absolute gain in valid execution against best matched-budget baseline, paired 95% CI excludes zero, and damage to valid controls ≤2 pp as a point estimate with CI reported; confirm on at least two held-out mechanism/template families. If checker fails but a replicated, important new diagnostic remains, write a diagnostic paper; if neither, stop. These are provisional planning thresholds, not guaranteed results. Do not redefine after seeing lockbox.

## 10. Command contract and completion report

Implement `uv run statvalid generate --config configs/pilot.yaml`, `validate-gold`, `run --config ... --max-calls 2000`, `score --run-id ...`, `report --run-id ...`, `freeze --manifest ...`, `reproduce --run-id ...`. Dry-run must enumerate planned calls, CPU replicas, disk, cost cap and seeds. CI runs mock inference + tiny deterministic simulations; no network. Tests cover generator invariances, known reference properties, split leakage, truth access, prompt counterbalancing, cache invalidation, timeout handling, malformed output, independent seeds and reproducible figures. Sandbox generated code with no network/secrets, filesystem isolation and strict CPU/time/memory limits; prefer registry rather than arbitrary execution. Final status `READY`, `DIAGNOSTIC_ONLY`, `NOT_MET`, or `BLOCKED` with evidence and exact commands. A passed unit test is not a scientific result. Never claim results not generated.
