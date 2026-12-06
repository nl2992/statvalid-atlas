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
| 2 | 2026-12-03 | 4/10 (docs/reviews/2026-12-03_round2_codex.md) | 4/10 self-applied: same fatal-flaw profile (unaudited mapping, controls R=0 interface effect, narrow templates, small models); evidence broader (4 models) but not stronger | unaudited generation labels (extractor errors A119/A005 outside G_hi); R=0 on controls in all models; template breadth; narrow registry endpoint; small models |
| 3 | 2026-12-04 | 4/10 (docs/reviews/2026-12-04_round3_codex.md; six models, P2 complete) | 4/10 self-applied: same profile; more models do not address the audit or the R=0-on-controls interface confound | no adjudicated audit (G_hi 8.4pp > 5pp gate; A119/A005 mis-mappings outside sensitivity); recognition interface confounds know-vs-do (684/684 control recognitions wrong); single-choice endpoint; narrow templates, small Q4 models; no practical-value comparison |

Status 2026-12-03 20:10: the remaining gap to 8 cannot be closed by autonomous compute. Needed, in order: (1) human mapping audit (artifacts/audit/audit_sheet_v2.csv, 112 outputs stratified by status; key in gitignored artifacts/audit_private/), (2) P3 freeze with the evaluator e0.3 fix, own-plan judgment, an interface that handles "both", and structurally new hand-authored lineages, (3) one stronger model, (4) independent extractor. The loop continues to run P2 models as they download and to re-review after each material change; it will not claim 8 without the audit.
| 4 | 2026-12-04 | Codex 6.1 medium: 4/10 (docs/reviews/2026-12-04_round4_codex.md); idea-evaluator not re-run | collider text, cross-field check, rec_view, 10k draws fixed; own-plan view, efficiency controls, counterexamples open |

| 5 | 2026-12-05 | Codex 6.1 medium: 4/10 (docs/reviews/2026-12-05_round5_codex.md); no model evidence yet | P3 had no model runs |
| 6 | 2026-12-06 | Codex 6.1 medium: 5/10 (docs/reviews/2026-12-06_round6_codex.md; six P3 models complete) | idea-evaluator not re-run this round | unaudited mapping incl. extraction error in specified_invalid; pooled delta_F +0.076 flips to -0.076 under mapping sensitivity; judge reporting (missing answers); 12 fault lineages; multiplicity wording |
