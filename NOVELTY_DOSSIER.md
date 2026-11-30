# Novelty dossier: statvalid-atlas (Paper 5), 2026-11-30

The repository root is the current working directory, read-only for you. Primary files: `docs/spec.md`, `docs/mechanisms.md`, `docs/novelty_matrix.md` and `src/statvalid/`. Executor notes are not evidence; verify any claim you rely on, by search if you can.

## Proposed work

**H1 (diagnostic).** Language models can recognise that a statistical procedure is invalid for a study (paired critique task, both orders). Yet in an independent task about the same study, with no hint, they generate a plan that commits that same violation. Four features:
- the same model gets four views of the same task: recognition, generation, repair and consequence prediction;
- a generated plan is typed and mapped to a registry procedure, then **executed on fresh simulated draws** and scored by its operating characteristic: FWER, type-I error, CI coverage, or forecast/selection optimism, against criteria declared before the run;
- each fault has a **matched valid control** in which the conventional procedure is valid, which penalises blanket conservatism;
- six mechanisms (multiplicity, optional stopping, clustered dependence, forecasting leakage via a post-outcome covariate, model selection on the test set, confounding) with 120 task families (`docs/mechanisms.md`).

**H3 (method).** A claim-conditioned validity checker:
1. parse the claim into a typed contract (estimand, design, availability clock, sampling/selection, dependence, uncertainty);
2. statically check the proposed procedure against the observed assumptions;
3. minimally repair it, or refuse.

It is compared with budget-matched critique, checklist (StatQA-style), forensic log/code prompts (Luo et al.) and tool use.

## Core claims to check

1. The same model's recognition of a statistical-validity violation dissociates from the procedures it generates, measured by a paired design on identical tasks.
2. The gold for generated procedures is executable operating characteristics on fresh draws, not labels, reference answers or LLM judges.
3. Matched valid controls, so that the gap cannot be explained by conservatism or position bias.
4. A cross-mechanism atlas (six inferential mechanisms) of this gap.
5. H3: a typed-contract checker improves valid execution over matched-budget critique and tool baselines.

## Candidate prior work

[V] = existence checked by the executor on the arXiv abstract page or in the paper. [UNVERIFIED] = search snippet only.

- **Ebadian et al., Tampered ML (EMNLP 2026)** [V]: 1,858 original/tampered ML proposal pairs; recognition only, in both orders. The discussion says generation is not measured and names it as a next question.
- **Luo et al., "The more you automate, the less you see" (PNAS 2026)** [V]: two AI-scientist systems on one synthetic task. Covers commission of four pitfalls (benchmark selection, leakage, metric misuse, post-hoc selection) and, separately, recognition by an LLM auditor (53.7% from the manuscript, 81.5% with logs). Not the same model on both sides; label gold.
- **Leban et al., CausalDS (arXiv 2607.08093)** [V]: SCM-generated causal scenes. Identification-gated tasks with abstention; interval coverage scored. Reports dissociation: structure recovered, but identification calls fail and intervals undercover.
- **Miao, Mu, Chen, Zou, Fisher-R1 / P-Bench (arXiv 2608.07437, v2 25 Nov 2026)** [V]: 425 open-ended hypothesis-testing tasks from real papers' data and course materials. Answer keys are logged runs of canonical reference code, audited by experts. Traps include outliers, heteroskedasticity and clustered observations; multiple testing is out of scope. RL reward: closeness of the p-value on a z scale plus a reject-decision match. Recognition vs execution appears only as an anecdote.
- **Ahn, Kamoi, Atil et al., Bridging the Know–Act Gap / FaultyScience (arXiv 2603.22619)** [V]: the same models are prompted discriminatively vs generatively on ill-posed science questions (false premise, contradiction, missing information). A large gap is measured, e.g. Qwen2.5-72B 95.0 vs 10.8. Not statistical validity. Fix: task-level autoregressive self-distillation.
- **Pradhan & Goley, Trust but Don't Verify (arXiv 2606.05403)** [V]: models detect fabricated statistics in isolation but not during multi-source synthesis. A recognition-vs-use gap in source evaluation, not in analysis.
- **Thomas, Gligoric, Shah, Mitigating LLM-based p-Hacking (arXiv 2606.27687)** [V]: whether p-hacks carry over to the next model; a preregistration protocol.
- **Miao, Pritchard, Zou, The Agentic Garden of Forking Paths (arXiv 2607.01507)** [V]: persona-driven divergence in agent analyses, with the m-value and Agentic Bootstrap fixes. Covers specification search.
- **Shi et al., SDABench (2607.11079)** [V]; **Zhu et al., StatABench (2606.22977)** [V]; **StatQA (NeurIPS 2024)** [V]; **QRData (ACL Findings 2024)** [V]; **SPOT (2505.11855)** [V]: statistical or data analysis benchmarks scored on answers, labels or judges.
- **Saunders et al. 2022** (self-critiquing; generator–discriminator gap) [V via citation]; **Jiang et al. 2025** (SELF-[IN]CORRECT) [V via citation]; **Davidson et al. 2026** (factual generation–verification gap, arXiv 2605.27564) [V via citation].
- [UNVERIFIED]:
  - SoundnessBench (arXiv 2605.30329): judging the soundness of research ideas;
  - "Beyond Accuracy: diagnostic benchmark for hypothesis-driven experiment planning" (arXiv 2611.29467);
  - LeakBench (arXiv 2610.26088): prediction-time leakage by clinical modelling agents;
  - "Inference after coding agents" (arXiv 2611.23174): selective inference after agentic testing;
  - "Evaluating LLM research agents as tests of return predictability" (arXiv 2611.04070): planted-signal worlds;
  - "many AI analysts, one dataset" (arXiv 2602.18710).

## Questions

1. Is H1 novel? What is the closest prior work, and what is the delta in one sentence a reviewer could verify?
2. Does any paper, in the list or found by your own search, already measure the *same model's* recognition of a statistical-validity flaw against its *generated* procedures, with executable operating-characteristic gold? Name it if so.
3. Is H3 novel relative to Fisher-R1 (RL with verified rewards), FaultyScience's fix, Luo's forensic auditor and StatQA-style checklists?
4. Which of the [UNVERIFIED] items, if real, would most threaten the delta?
5. Give a verdict per the limits below.

=== NOVELTY VERDICT LIMITS (these bound how you judge, never how widely you search) ===
Search exhaustively; judge calibrated. Two failures waste months equally:
passing an idea a published paper already contains, and killing a viable idea
because the territory has neighbors.
1. Proximity is information, not a verdict. Someone working nearby goes in the
   report; it is not by itself a reason to reject.
2. ABANDON has exactly one qualification: a specific published paper already
   contains this result — name that paper. No named paper, no ABANDON.
3. Crowded-but-deltaed is PROCEED: state the delta in one sentence a reviewer
   could verify. Thin or contested delta is PROCEED WITH CAUTION — say what
   would make it carry, not why it should die. CAUTION is not a safe middle:
   if you cannot name the specific thing that makes the delta thin, the
   verdict is PROCEED.
4. Concurrent or competing work is not a veto. That is a race — report it and
   let the user decide whether to run it.
5. A direct attack on a central problem is legitimate novelty when nobody has
   executed it well. "This area is hot" does not mean "this area is taken."
6. This check is an early gate, never the last one — more triage, pilots, or
   external review still stand between any idea and a paper, whatever order
   this run uses. A wrongly passed idea dies cheaply at one of them; a wrongly
   killed idea is never seen again. When torn between two verdicts, choose the
   more permissive one.
Say plainly when an idea clears the check. Do not manufacture overlap.

Budget note: the account has a tight quota. Prefer reading this dossier, `docs/mechanisms.md` and `docs/novelty_matrix.md`; web-search only to check the [UNVERIFIED] items and for any direct same-model recognition-vs-generation study of statistical procedures.
