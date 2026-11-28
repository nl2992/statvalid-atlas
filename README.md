# StatValid Atlas

**Correct Code, Invalid Science: Measuring and Repairing the Statistical Validity Gap in Language Models.** Targets ACL 2027 main, with Findings as the fallback.

**Status: Stage 0 scaffold. There are no empirical results yet.**

This project asks whether LLMs that can *recognise* a violated statistical assumption still *execute* a procedure that violates it. It then tests whether a claim-conditioned validity checker (CCVC) fixes this better than critique and tool-use baselines given the same budget. The primary endpoint is `valid_exec_rate`. It uses executable ground truth on fresh draws: type-I error, coverage or estimand recovery. It does not use code correctness or agreement with an LLM judge.

| doc | contents |
|---|---|
| [docs/spec.md](docs/spec.md) | Full build specification (the source of truth) |
| [PLAN.md](PLAN.md) | Phases, gates and implementation status |
| [AGENTS.md](AGENTS.md) | Engineering contract and prohibitions |
| [docs/charter.md](docs/charter.md) | Hypotheses and endpoints |
| [docs/novelty_matrix.md](docs/novelty_matrix.md) | Closest papers, overlap and disqualifiers |
| [docs/protocol.md](docs/protocol.md) | Task families, views, splits and statistics |
| [docs/decision_log.md](docs/decision_log.md) | Dated decisions and pre-declared thresholds |
| [docs/results.md](docs/results.md) | Results index (run IDs only) |

## Setup

```bash
uv sync
uv run pytest
uv run python -I scripts/fetch_papers.py
```

`fetch_papers.py` downloads PDFs into `papers/pdf/`, which is gitignored.

The `statvalid` CLI subcommands (`generate`, `validate-gold`, `run`, `score`, `report`, `freeze`, `reproduce`) are **planned interfaces**. None is implemented yet.
