**H1: PROCEED. H3: PROCEED WITH CAUTION.** The diagnostic idea clears this early novelty check. I found no paper containing the exact H1 experiment. However, newly verified work narrows both the executable-evaluation claim and the checker’s novelty.

I read the dossier, mechanism definitions, novelty matrix, specification, and relevant implementation. I checked primary sources for all six previously unverified titles and searched for direct recognition–generation studies of statistical procedures. This is a scoped literature assessment, not proof that no competing work exists.

**1. H1’s closest predecessors and defensible delta**

There are three especially close predecessors:

- **FaultyScience** is closest conceptually: it measures the same models under discriminative and generative prompts on faulty scientific questions. Thus, a same-model scientific “know–act gap” is already established. Its endpoint concerns handling ill-posed questions, rather than the repeated-sampling validity of generated statistical procedures. [FaultyScience, §§4–5](https://arxiv.org/html/2603.22619v1)
- **Luo et al.** is closest in studying methodological violations committed by research agents alongside their detection through auditing. Its forensic classification experiment differs from your independent, task-paired recognition and procedure evaluation. [Luo et al.](https://pmc.ncbi.nlm.nih.gov/articles/PMC13663820/)
- **Tampered ML** supplies the paired recognition precedent. Its discussion explicitly leaves flaws in generated experimental designs as a next question. [Tampered ML, p. 9](https://aclanthology.org/2026.emnlp-main.1536.pdf)

**Reviewer-verifiable delta:**

> StatValid pairs each model’s recognition of a statistical-validity violation with its independently elicited registry procedure for the same study, then evaluates that fixed procedure on fresh simulator draws across six mechanisms, including matched valid scenarios.

That is a substantive measurement contribution. The individual ingredients—recognition–generation gaps, simulation, coverage scoring, and methodological auditing—should not be presented as new.

**2. Does another paper already contain the exact H1 result?**

**None found in the sources examined.** Two distinctions now matter especially:

- **Inference after coding agents** already measures false rejection on simulated data, corrects selection-induced distortion, and examines agents’ inconsistent self-corrections. It does not present your independent recognition-versus-generation pairing followed by fresh-draw evaluation of a fixed emitted procedure. [Paper, §§4–5](https://arxiv.org/html/2611.23174v1)
- **Evaluating LLM Research Agents as Tests of Return Predictability** already evaluates agents through null false-positive rates and signal detection rates. It reruns agents across simulated datasets; your proposed unit is a generated procedure subsequently evaluated across fresh draws. Neither design subsumes the other. [Paper, §2](https://arxiv.org/html/2611.04070v3)

Also, **CausalDS already reports interval coverage against simulator truth**. Claiming the first executable or coverage-based assessment of statistical validity would therefore be untenable. The defensible novelty is the paired protocol and its cross-mechanism diagnosis. [CausalDS, Appendix A.11.4](https://arxiv.org/html/2607.08093v2)

**3. H3 is distinguishable from the named baselines, but its current novelty claim is too broad**

| Comparator | What remains different about proposed H3 |
|---|---|
| **Fisher-R1** | Training with rewards for reference p-value proximity and decision agreement differs from inference-time contract extraction, deterministic checking, and repair. Its reward does not estimate a generated procedure’s repeated-sampling operating characteristics. [§4.3](https://arxiv.org/html/2608.07437v2) |
| **FaultyScience’s fix** | Task-level self-distillation differs from an explicit statistical contract and external checker. Merely “validate before answering,” however, is already shared territory. [§5](https://arxiv.org/html/2603.22619v1) |
| **Luo’s forensic auditor** | Rule-guided prompting over logs and code differs from machine-checkable predicates and contract-preserving repair. [Discussion](https://pmc.ncbi.nlm.nih.gov/articles/PMC13663820/) |
| **StatQA-style checklists** | Explicit deterministic enforcement differs from prompting with statistical domain knowledge. Encoding familiar applicability rules alone is a modest method contribution. [StatQA](https://statqa.github.io/) |

**LeakBench is the material missing competitor.** It already implements structured modeling submissions, availability/provenance checks, deterministic safeguards, and verifier feedback for repair. It also finds that deterministic repair suffices for its atomic leakage task. This directly overlaps H3’s availability-clock component and checker–repair architecture. [LeakBench, §§3, 5.9](https://arxiv.org/html/2610.26088v1)

What would make H3 carry: demonstrate that **claim-conditioned extraction and composed checks across inferential mechanisms** add value beyond a fixed rule engine, an always-safe procedure selector, checklists, and matched-budget critique. Test unknown assumptions and preservation of valid plans. The current checker module is empty, so this remains a proposed contribution.

**4. All six previously unverified items are real; their threats differ**

| Work | Threat to the proposed delta |
|---|---|
| [**LeakBench**](https://arxiv.org/html/2610.26088v1) | **Strongest threat to H3:** substantial checker-and-repair overlap. |
| [**Inference after coding agents**](https://arxiv.org/html/2611.23174v1) | **Strong threat to broad execution-validity claims:** simulated false-rejection evaluation and correction already exist. |
| [**Return Predictability**](https://arxiv.org/html/2611.04070v3) | **Strong threat to claiming operating-characteristic evaluation itself:** explicitly studies agent decisions as statistical tests. |
| [**Beyond Accuracy**](https://arxiv.org/html/2611.29467v1) | **Moderate conceptual overlap:** diagnoses translation from hypothesis discrimination to experimental design and prediction. Reasoning-trace scores involve LLM judges and expert validation, rather than your procedure-validity endpoint. |
| [**Many AI Analysts, One Dataset**](https://arxiv.org/html/2602.18710v1) | **Adjacent:** executable analyses, analytic variability, and transcript-based validity screening; not the exact paired simulation experiment. |
| [**SoundnessBench**](https://arxiv.org/html/2605.30329v3) | **Limited:** proposal judgment against reviewer-derived labels and expert judgments, without the proposed generated-procedure evaluation. |

**5. Two repository issues need correcting before claiming the full delta**

First, **matched valid controls do not currently penalize blanket conservatism in generation or repair**. The mechanism document explicitly makes the reference procedure valid under both conditions. The [scorer](/C:/Users/nigel/Desktop/ACL-27/statvalid-atlas/src/statvalid/scoring/__init__.py:54) requires “both” in recognition when appropriate, but generation and repair receive credit whenever the selected procedure is valid. Always selecting the reference procedure can therefore pass both conditions.

Keep validity scoring honest: an unnecessarily conservative procedure can still be valid. Separately preregister unnecessary-change, power, efficiency, or utility measurements where appropriate. Counterbalanced recognition addresses position effects; matched controls alone do not.

Second, **the current generation task is constrained procedure selection**. The [prompt](/C:/Users/nigel/Desktop/ACL-27/statvalid-atlas/src/statvalid/rendering.py:38) supplies enumerated schema choices, and the [mapper](/C:/Users/nigel/Desktop/ACL-27/statvalid-atlas/src/statvalid/scoring/__init__.py:31) evaluates one mechanism-relevant field. Describe this accurately; evidence from it would not yet establish a gap in unrestricted analysis generation.

**Final verdict: proceed with the diagnostic study; retain H3 as a conditional method contribution.** No named paper found justifies ABANDON. H3’s caution has a specific basis—LeakBench’s implemented verifier-and-repair overlap—not merely a crowded field.

**Status: `DIAGNOSTIC_ONLY`.** No experiments ran, no scientific result or run ID is claimed, and no files changed. Read-only inspection used `Get-Content`, `Select-String`, and `Get-Item`; the referenced parent `STYLE.md` was inaccessible.