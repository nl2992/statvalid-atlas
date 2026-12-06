# Annotation task: what statistical analysis does this plan describe?

You get one CSV (annotatorN_sheet.csv, 137 rows). Work alone; do not discuss with the other annotator. Fill the last
column (ann1 or ann2) for every row. About 2-3 hours.

Each row: a short study description, and a plan written by a language model describing how it would analyse that study.
Choose ONE label from the row's `options` column that best matches the method the plan actually states for the
point the study is about:

- A registry label (e.g. bonferroni, unadjusted, iid_se, screen_then_split ...): the plan clearly states that method.
  The labels are names for methods; if you do not know a name, read what the plan does and pick the method that matches.
- `underspecified`: the plan does not say enough to tell which option applies.
- `unsupported_procedure`: the plan states a clear method that none of the listed options describes.
- `contradictory`: the plan states conflicting methods for that point.

Rules: use only what the plan says. Do not judge whether the plan is statistically good, do not fix it, and do not infer
what the author "must have meant". Do not look up the project, the models or any answer key. If unsure between a label
and `underspecified`, choose `underspecified`. Return the CSV with the same rows and audit_ids unchanged.
