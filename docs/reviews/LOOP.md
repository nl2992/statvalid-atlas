# StatValid autonomous improvement loop (started 2026-12-03)

Stop condition (user): continue until the project is **rated 8/10** by the independent reviewers below. Not before.
The rating must come from the reviewers, never from me, and the same prompt/rubric each round (no goalpost shifts).

Each iteration, in order:
1. State check: `artifacts/runs/p1-1299132d/cache.jsonl` line count vs cap 1,760; `../p1_full.log`; `../p2_wait.log`. Never exceed a frozen cap; do not analyse partial results.
2. If a run finished: re-score from cache (free), run `scripts/analyse_pilot.py` on the table, record numbers in docs/results.md (computed values only), commit, push to origin p1-infrastructure.
3. Review: (a) Codex 6.1 medium, read-only: `C:/Users/nigel/.codex/plugins/.plugin-appserver/codex.exe exec -m gpt-6.1-sol -c model_reasoning_effort=medium -s read-only -C <repo> -o docs/reviews/<date>_roundN_codex.md "<fixed rubric prompt>"`; (b) HKUSTDial Supervisor-Skills rubric via the `idea-evaluator` skill (and `benchmark-paper-template` completeness audit). Never ultra/xhigh. Record the numeric score from each.
4. Fix what the reviewers flag (ranked), keeping honest limits (exploratory vs confirmatory, extractor sharing weights, 2 small models, etc.). Tests pass before every push.
5. Update the table below, commit, push.
6. If both scores >= 8: stop the loop and report. Otherwise ScheduleWakeup (1200-1800 s, or longer while a run is in flight).

Hard rules: local-model calls only through the frozen runner (cap + ledger); no API keys; no inflating claims to chase a score; if a reviewer's concern needs the human audit (G1) or new lineages, say so and queue it rather than faking it.

| round | date | Codex 6.1 medium | idea-evaluator | main blockers |
|---|---|---|---|---|
| 1 | 2026-12-03 | 4/10 (docs/reviews/2026-12-03_round1_codex.md) | 4/10 (self-applied skill, see 2026-12-03_round1_idea_evaluator.md) | no human mapping audit; extractor shares weights; R=0 on controls ("both" never chosen); G2 fails as pre-declared; 2 small models, 30 lineages |
| 2 | 2026-12-03 | 4/10 (docs/reviews/2026-12-03_round2_codex.md) | pending | unaudited generation labels (extractor errors A119/A005 outside G_hi); R=0 on controls in all models; template breadth; narrow registry endpoint; small models |
