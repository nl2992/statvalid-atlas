# Novelty check report (2026-11-30)

This was the ARIS `novelty-check` workflow.
- **Phase B:** web searches (extended mode) plus reading of the candidates' abstracts and full texts. The arXiv abstract and HTML pages were read through a fetch agent.
- **Phase C:** Codex CLI, `gpt-6-astra` at effort **high** (the user caps effort at high), read-only, thread `01a22e6c-4237-70a0-9fce-08bef9a45ba0`. The dossier is `NOVELTY_DOSSIER.md`; the raw verdict is `.aris/traces/novelty-check/2026-11-30_run01/response.md`.
- **Verification:** the reviewer checked all six items the dossier had marked [UNVERIFIED] against their primary sources; all are real. `verify_papers.py` was not available, so paper existence rests on the arXiv, ACL and PMC pages themselves.

## Proposed method

**H1** is a diagnostic. The same model gets paired views of a study: does it recognise a statistical-validity violation, and does it independently commit it when choosing a procedure? The chosen procedure is executed on fresh simulated draws and scored by its operating characteristics, across six mechanisms with matched valid controls.

**H3** is a claim-conditioned typed-contract checker with repair.

## Core claims

1. **Same-model recognition vs generation gap.**
   - *Closest:* FaultyScience (Ahn, Kamoi, Atil et al., arXiv 2603.22619) already measures a same-model discriminative-vs-generative gap on faulty science questions (for example Qwen2.5-72B, 95.0 vs 10.8).
   - *Delta:* the flaws are statistical validity, not ill-posed questions, and the endpoint is the repeated-sampling validity of the generated procedure.
2. **Executable operating-characteristic gold.**
   - *Closest:* CausalDS (2607.08093) scores causal intervals by coverage against simulator truth. "Inference after coding agents" (2611.23174) measures agents' false rejections on simulated data and corrects for selection. The return-predictability study (2611.04070) treats agent decisions as statistical tests, with null false-positive rates.
   - *Delta:* we fix one *emitted procedure* and evaluate it on fresh draws, paired with the same model's recognition. Operating-characteristic evaluation itself is **not new** and must not be claimed.
3. **Matched valid controls.**
   - *Closest:* none found.
   - **Caveat from the reviewer, accepted:** as built, the controls do *not* penalise blanket conservatism in generation or repair. The reference procedure is valid under both conditions, so a model that always picks it scores perfectly. The controls only bite in recognition, where "both" is the right answer.
4. **A cross-mechanism atlas of six inferential mechanisms.**
   - *Closest:* Luo et al. (PNAS 2026) cover four ML pitfalls, with commission and auditor recognition separately. Tampered ML covers recognition only and names generation as an open question.
   - *Delta:* the scope and the paired design.
5. **H3 checker.**
   - *Closest:* **LeakBench (arXiv 2610.26088).** It already has structured submissions, availability and provenance checks, deterministic safeguards, and verifier feedback for repair, and finds deterministic repair is enough for its leakage task.
   - Also close: Fisher-R1 (2608.07437; RL with p-value-proximity rewards), the FaultyScience fix (self-distillation), Luo's forensic auditor, and StatQA-style checklists.
   - *Delta:* claim-conditioned extraction plus checks composed across inferential mechanisms. Unproven so far; the checker module is empty.

## Closest prior work

| paper | year | venue | overlap | key difference |
|---|---|---|---|---|
| FaultyScience / Know–Act gap (Ahn, Kamoi, Atil et al., 2603.22619) | 2026 | arXiv | same-model discriminative vs generative gap in science | ill-posed questions, not statistical validity; judged answers, not procedure operating characteristics |
| Luo et al., "The more you automate, the less you see" | 2026 | PNAS | agents commit leakage and post-hoc selection; an LLM auditor recognises them | not the same model; label gold; one ML task |
| Tampered ML (Ebadian et al.) | 2026 | EMNLP | paired recognition in both orders | recognition only; generation explicitly left open |
| CausalDS (Leban et al., 2607.08093) | 2026 | arXiv | simulator-truth coverage, abstention, dissociation inside causal analysis | causal only; no paired recognition view |
| Inference after coding agents (2611.23174) | 2026 | arXiv | false rejection on simulated data; agent self-corrections | no independent recognition-vs-generation pairing |
| Return predictability with planted signals (2611.04070) | 2026 | arXiv | agent decisions scored as tests (null false-positive rate) | reruns agents per dataset; no paired recognition |
| Fisher-R1 / P-Bench (Miao, Mu, Chen, Zou; 2608.07437 v2) | 2026 | arXiv | hypothesis-testing validity, including clustered-data traps; RL fix | reference-answer keys from real data; no multiple testing; no recognition comparison |
| LeakBench (2610.26088) | 2026 | arXiv | **checker and repair for availability leakage** | single mechanism (clinical leakage); no recognition gap |
| Beyond Accuracy: experiment planning (2611.29467) | 2026 | arXiv | translating hypothesis discrimination into design | LLM-judge and expert scoring |
| Many AI analysts, one dataset (2602.18710) | 2026 | arXiv | executable analyses, analytic variability | not a paired simulation |
| SoundnessBench (2605.30329) | 2026 | arXiv | judging proposal soundness | recognition only, against reviewer labels |
| StatQA, QRData, StatABench, SDABench, SPOT | 2024–26 | various | statistical or data-analysis benchmarks | answers, labels or judges; no procedure operating characteristics |

## Overall assessment

- **H1 score: 6/10. PROCEED.** No paper found contains the paired experiment. The ground around it is crowded but the delta is clear, and the same-model "know–act" framing is already established outside statistics.
- **H3 score: 4/10. PROCEED WITH CAUTION.** It is specifically thinned by LeakBench's verifier-and-repair design. It carries only if claim-conditioned, cross-mechanism checks beat a fixed rule engine, an always-safe procedure selector, checklists and matched-budget critique, while preserving valid plans.
- **Key differentiator:** the same model's recognition is paired with the fresh-draw operating characteristics of the procedure it independently emits, across six mechanisms.
- **Risk a reviewer would cite:** FaultyScience (the gap is known), CausalDS and "Inference after coding agents" (simulation-based validity scoring is known), LeakBench (the checker).

## Suggested positioning (one sentence a reviewer can check)

StatValid pairs each model's recognition of a statistical-validity violation with its independently elicited registry procedure for the same study, then evaluates that fixed procedure on fresh simulator draws across six mechanisms, including matched valid scenarios.

## Design corrections triggered by this check

1. **Conservatism.** Stop claiming that the controls penalise conservatism in generation. Validity scoring stays honest: a needlessly conservative procedure is still valid. Before any model run, preregister a separate cost-of-conservatism endpoint: unnecessary change in repair on controls, plus power, efficiency or utility loss where a control makes the conservative choice costly. Stage 2 must add controls where the reference procedure *is* costly. Under most current controls it is identical to the conventional one (for example Holm with k = 1).
2. **Generation is constrained.** The generation view is constrained selection from an enumerated typed schema, scored on one field. Describe it that way. An unrestricted generation condition (a free-text plan, or code in the sandbox) is needed before claiming a gap in open-ended analysis generation.
3. **Related work.** Cite FaultyScience, Inference after coding agents, the return-predictability study, Fisher-R1 and LeakBench. Make LeakBench a required H3 comparator, or at least a design reference.

## Status of the design corrections (later on 2026-11-30)

1. **Built (evaluator e0.2).** The efficiency and cost-of-conservatism endpoints are in place, and the model-selection control now makes the reference costly. Gold validation: always choosing the reference is inefficient in 20 controls (leakage, model selection), and unadjusted regression is inefficient in 9 confounding controls. See docs/mechanisms.md, "Scoring endpoints".
2. **Built.** The `free_generation` view has a logged extraction step, and the old view is renamed `constrained_generation`. A human audit of extraction is still needed before any claim about unrestricted generation.
