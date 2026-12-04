**4/10.** Within the requested cooperating-operator research-workflow scope, this is a useful exploratory diagnostic pilot, but current evidence is well below accept-track. Six model columns improve coverage; they do not resolve the measurement problems.

I independently recomputed the six-model CSV point estimates: **R = 0.3153, G = 0.5799, Δ = −0.2647**; fault-only **Δ = +0.2525**. These match the reported pool of `p1-1299132d` and the five P2 runs. There are **690 eligible model–task pairs, but only 30 lineages**.

The five weaknesses, ranked:

1. **Generation validity remains contaminated by extraction errors.** No adjudicated human audit exists; the shared extractor is also an evaluated model. Its reported sensitivity is already **8.40 percentage points**, exceeding the frozen five-point gate, and omits errors labelled invalid or underspecified.  
   **Cheapest fix:** complete blinded adjudication of cached outputs across every status and all six models; publish a versioned rescore without new inference.

2. **The central contrast confounds competence with the recognition interface.** All **684 eligible control recognition responses** are incorrect. Recognition requires success twice, while generation requires one mapped answer. Thus neither the negative primary gap nor positive fault-only gap isolates “knowing versus doing.”  
   **Cheapest fix:** retain the frozen endpoint, publish answer/order diagnostics, then preregister a small new-lineage replication judging each proposal separately.

3. **The endpoint verifies one registry choice, not an entire workflow.** [Scoring](/C:/Users/nigel/Desktop/ACL-27/statvalid-atlas/src/statvalid/scoring/__init__.py:44) maps the mechanism-relevant field; other procedural details generally matter only through contradiction markers.  
   **Cheapest fix:** consistently call this “mapped mechanism-specific choice validity” and audit supported plans for consequential mismatches.

4. **Task diversity and generalization are weak.** Five domain substitutions and two sizes per mechanism provide limited structural variation. Six small Q4 configurations do not establish performance of stronger research assistants.  
   **Cheapest fix:** independently author a small, structurally different task set and evaluate one stronger model with adjudicated mapping.

5. **Practical workflow value is unestablished.** Always choosing the reference is valid on every resolvable task. That does not invalidate a measurement paper, but validity alone cannot demonstrate adaptive operator assistance.  
   **Cheapest fix:** report existing repair, efficiency and valid-control damage outcomes against both deterministic policies, with evaluator caveats.

**Claims supported now:** under frozen scoring, the six-model pool has a negative primary recognition–generation difference, a positive descriptive fault-only difference, and pervasive control-recognition failure. Gold resolves 115/120 tasks under the declared evaluator. **G0 passes, G1 is not evaluable, G2 fails.**

**Claims unsupported:** a general statistical know–do gap; faithful full-workflow execution; reliable true generation-failure rates; transfer to new structures or real workflows; checker effectiveness; confirmatory replication.

**Could bugs change headline numbers? Yes.** I verified audit A119 excludes the unavailable feature but is scored invalid; A005 explicitly says no adjustment but is scored underspecified. Correct mapping would change **G and Δ**. Neither is covered by [the current sensitivity statuses](/C:/Users/nigel/Desktop/ACL-27/statvalid-atlas/src/statvalid/analysis.py:19). The e0.2 [leakage evaluator](/C:/Users/nigel/Desktop/ACL-27/statvalid-atlas/src/statvalid/procedures/reference/leakage.py:48) also misprices efficiency; it does not alter current validity headlines. I found no arithmetic discrepancy in the pooled point estimates.

**Status: DIAGNOSTIC_ONLY.** No files modified. Verification used `Get-Content`, `Import-Csv`, `Group-Object`, and `Measure-Object`; Python execution was denied, so confidence intervals were inspected, not rerun.