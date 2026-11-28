# Novelty matrix

Fill each row in **after reading the paper and its appendices**. PDFs are in `papers/pdf/` (see `papers/manifest.csv`).

| paper | protocol | release / licence | overlap | disqualifier? | reproduced |
|---|---|---|---|---|---|
| Ebadian et al., Tampered ML (EMNLP 2026) | 1,858 paired designs; both-order accuracy | Only a public subset is released; the rest is restricted (never train on it or republish it) | Recognition side of H1 | | ⬜ |
| Luo et al., PNAS 2026 | 4 pitfalls; 2 AI-scientist systems | | Forensic prompt (B7) | Do not claim the 4 pitfalls as ours | ⬜ |
| Shi et al., SDABench (2607.11079) | 527 real + 6,000 synthetic instances; 5-stage taxonomy | | Granularity of diagnosis | | ⬜ |
| Leban et al., CausalDS (2607.08093) | SCM scenes + stories; coding and abstention | Code and HF data released | Causal subset (B8) | SCM-generated causal tasks are not novel. Full PDF now in papers/pdf (v2, 14 Oct 2026); **read before freezing causal tasks** | ⬜ |
| Zhu et al., StatABench (2606.22977) | 404 closed + 30 open tasks; LLM judge | Code released | Transfer only | | ⬜ |
| StatQA (NeurIPS 2024) | 11,623 applicability examples | | B3 checklist | | ⬜ |
| QRData (ACL Findings 2024) | Real-data QR; CoT, PoT, ReAct | | B6; transfer | | ⬜ |
| StatLLM (Sci Data 2026) | 207 coding tasks with human evaluation | CC BY 4.0 (Zenodo) | External checks | | ⬜ |
| SPOT (2505.11855) | Error detection in real papers | HF data | Optional transfer | | ⬜ |
| Reproducible LLM-assisted analyses (PMC 2026) | Provenance practice | | Infrastructure | | n/a |

**Novelty boundary:** we do not claim novelty for statistical assumption reasoning, counterfactual datasets, SCMs, procedural audits or tool-assisted analysis. The candidate contribution is a controlled, paired evaluation across mechanisms that links four things: recognising the problem, the procedure the model generates, that procedure's operating characteristics, and repair.
