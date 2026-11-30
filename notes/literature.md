# Literature notes

Downloaded PDFs: `papers/pdf/` (gitignored); status in `papers/fetch_report.csv`. Titles verified with pdftotext on 2026-11-28.

## Still to obtain manually
- luo2026automate (PNAS 2026; PMC13663820) - PMC blocks automated download
- statllm2026 (Scientific Data 2026; doi 10.1038/s41597-026-06731-4) - Nature blocked automated download
- repro2026llmanalyses (PMC13576654) - PMC blocks automated download

## Notes
- Tampered ML: only a public subset is released; restricted items must never be trained on or republished.
- CausalDS: the full PDF (v2) is now available; read it before freezing the causal tasks.

## Reading pass, 2026-11-30 (results in docs/novelty_matrix.md)
- Text was extracted from the 7 downloaded PDFs with `pypdf` in a throwaway uv environment; the PDFs carry owner-password flags. The extracted text stayed in the session scratchpad and was not committed.
- Luo et al. (PNAS) was read from the PMC HTML. The fetch was truncated at about 60% and the SI was not read; the per-pitfall commission rates are still to be checked in the SI.
- StatLLM and the reproducibility paper are still unread.
- Main updates to the novelty boundary:
  - Tampered ML explicitly leaves generation open.
  - Luo et al. already pair commission with recognition for leakage and post-hoc selection, though not within one model and not with operating-characteristic gold.
  - CausalDS already reports a structure-vs-execution dissociation, including undercovered intervals, in causal analysis.
- Licences found: StatQA GPL-3.0; StatABench GPL-3.0; QRData "not for commercial use" (no formal licence in the paper); Tampered ML public subset only, not for training, canary string.
- Licences not stated in the papers (check the repos and dataset cards): CausalDS, SDABench, SPOT, the Luo et al. code.
- New references to add: Saunders et al. 2022 (self-critiquing; generator–discriminator gap); Jiang et al. 2025 (SELF-[IN]CORRECT); Davidson et al. 2026 (factual generation–verification gap, arXiv 2605.27564); Cobbe et al. 2021.
