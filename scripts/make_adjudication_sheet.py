"""After both annotators return: list the rows where they disagree for the third-party adjudicator.
Usage: python scripts/make_adjudication_sheet.py annotator1_done.csv annotator2_done.csv [--out adjudication_sheet.csv]
Writes audit_id, mechanism, study, plan_text, options, adjudicated (blank). The adjudicator sees the plan but NOT either annotator's label."""
import sys
import pandas as pd
a = pd.read_csv(sys.argv[1]); b = pd.read_csv(sys.argv[2])
m = a.merge(b[["audit_id", "ann2"]], on="audit_id")
d = m[m.ann1.astype(str) != m.ann2.astype(str)].drop(columns=["ann1", "ann2"]).assign(adjudicated="")
out = sys.argv[sys.argv.index("--out") + 1] if "--out" in sys.argv else "adjudication_sheet.csv"
d.to_csv(out, index=False)
print(len(d), "of", len(m), "rows disagree ->", out)
