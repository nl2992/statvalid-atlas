# P3 protocol (DRAFT, not frozen, no calls made). Written 2026-12-03 in response to the round 1 reviews (both 4/10).

Purpose: fix what the P1 pilot cannot answer. P1 stays exploratory; nothing here is chosen by peeking at a sealed test.

## What P1 showed and why P3 differs
- Macro delta was negative because both models never answer "both" on valid controls (R = 0.00), i.e. an interface/over-flagging effect, not generation. Fault-only delta was +0.17 (macro) with a large mapping sensitivity.
- Always-reference is valid on 100% of tasks, so validity alone cannot show an LLM benefit.
- Confounding and optional-stopping results depend on mapping or fail in both views.

## Pre-declared changes (to be frozen with a new config + prompt hash before any P3 call)
1. **Primary endpoint = fault tasks only**: delta_F = mean over fault tasks of (R - G), macro over model x mechanism, lineage-clustered. Controls are reported separately as two endpoints: false-alarm rate (R-style: chooses a flawed option as valid) and over-conservatism (G valid but inefficient). No pooled R-G across conditions.
2. **Recognition interface**: keep the two-option AB/BA task (comparable to P1) and add a separate single-plan judgment ("valid / invalid / underspecified") on the model's own free-text plan (own-plan judgment) and on the reference plan. Both-valid items are explicit: the prompt says either, both, or neither may be valid. Report single-order accuracy and order consistency separately.
3. **Mapping**: independent extractor from a third model family (a P2 model that is not an evaluated one) plus the human audit (two blinded annotators, adjudicated); G1 requires extractor-vs-adjudicated >= 0.95. Primary G uses adjudicated labels on the audited subset and the extractor elsewhere, with the bounds reported.
4. **New lineages**: structurally new (not noun-swapped) templates per mechanism, authored and gold-validated on development data before sealing: e.g. multiplicity with correlated outcomes and a gatekeeping structure; dependence with unequal cluster sizes and a cluster-level treatment; leakage with a preprocessing (scaling/selection) leak; confounding with a collider/mediator that must NOT be adjusted. Test lineages sealed before running.
5. **Models**: P1's two plus the P2 models (reported per model, equal weight); one stronger model on a balanced prespecified subset if a verified option fits the 8 GB GPU or an approved API budget exists.
6. **Baselines reported with every table**: always-reference, conventional, public-fact rule, and random.
7. **Claims language**: "validity of the mapped mechanism-specific registry choice"; no claim of full-workflow validity; no claim about models beyond those evaluated.

## Gates (unchanged thresholds unless noted; thresholds are engineering choices, not venue criteria)
G0 resolvable >= 90% per mechanism; G1 as above; G2 on the new primary endpoint delta_F >= 0.15 with a lineage-bootstrap CI excluding 0 on sealed test; G3 survives own-plan, cue and mapping controls.

## Budget (to be declared in robust-clarify/notes/llm_budget.md before launch)
Dev/validation subsets small and logged; sealed test 3 models x N instances x 7 calls plus 2 extra judgment calls; hard cap and ledger as in P1. Cap numbers are set when N is fixed from development-variance estimates.

## Dependencies
Human audit sheet (artifacts/audit/p1_audit_sheet.csv) to be filled by two annotators; GPU free of other jobs; P2 model outputs.
