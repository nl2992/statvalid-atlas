"""P3 baselines on the 48 confirmatory tasks: always-reference, conventional, and a public-fact keyword rule that
reads only the scenario text (no Truth). If the rule scores ~100% valid, the tasks are solvable by cue matching and a
model's success there says little. Gold: e0.3 at the draft's draw count. Writes artifacts/tables/p3-baselines.json."""
import json
from pathlib import Path

from statvalid.freeze import p3_tasks
from statvalid.generators.families import NAIVE, REFERENCE
from statvalid.runner import gold_for

ROOT = Path(__file__).resolve().parents[1]
DRAWS = int(__import__("sys").argv[1]) if len(__import__("sys").argv) > 1 else 2000
CUES = {  # scenario phrase that signals the fault -> choose the reference; otherwise the conventional default
    "multiplicity": "reaches significance",
    "dependence": "ranges from",
    "collider": "after the outcome was measured",
    "preprocessing": "most related to the outcome",
}


def rule(task):
    return REFERENCE[task.mechanism] if CUES[task.mechanism] in task.scenario else NAIVE[task.mechanism]


res, eff, excl = {}, {}, 0
for t, tr in p3_tasks():
    g = gold_for(t, tr, DRAWS, "e0.3")
    if not g.resolvable:
        excl += 1
        continue
    for name, pick in (("reference", REFERENCE[t.mechanism]), ("conventional", NAIVE[t.mechanism]), ("public_fact_rule", rule(t))):
        res.setdefault(name, {}).setdefault(tr.condition, []).append(pick in g.valid)
        eff.setdefault(name, {}).setdefault(tr.condition, []).append(pick in g.efficient)
out = {k: {c: {"valid_rate": sum(v) / len(v), "efficient_rate": sum(eff[k][c]) / len(v), "n": len(v)} for c, v in d.items()} for k, d in res.items()}
p = ROOT / "artifacts/tables/p3-baselines.json"
from statvalid.freeze import p3_task_digest
p.write_text(json.dumps({"draws": DRAWS, "evaluator": "e0.3", "task_digest": p3_task_digest(), "n_tasks": len(p3_tasks()),
                         "excluded_unresolvable": excl, "baselines": out}, indent=1), encoding="utf-8")
print(json.dumps(out, indent=1))
