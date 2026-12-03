"""Freeze the discovery / development / lockbox split by scenario lineage (spec §6; decision log 2026-12-01).

Lineage = study domain within a mechanism; the fault/control and size variants of a domain stay together.
Per mechanism, domains are ordered by sha256(GENERATOR_VERSION | mechanism | domain) and assigned
2 discovery, 1 development, 2 lockbox. Outcome-blind: no gold or model output is read.
Usage: uv run python scripts/freeze_split.py   (writes data/manifests/split-<generator version>.yaml)
"""
import hashlib
from pathlib import Path

import yaml

from statvalid.generators.families import DOMAINS, GENERATOR_VERSION, MECHANISMS

PLAN = [("discovery", 2), ("development", 1), ("lockbox", 2)]
out = {"generator_version": GENERATOR_VERSION, "rule": "sha256(version|mechanism|domain) order; 2/1/2", "split": {}}
for m in MECHANISMS:
    doms = sorted((d[0] for d in DOMAINS[m]), key=lambda d: hashlib.sha256(f"{GENERATOR_VERSION}|{m}|{d}".encode()).hexdigest())
    i, assign = 0, {}
    for name, k in PLAN:
        for d in doms[i:i + k]:
            assign[d] = name
        i += k
    out["split"][m] = assign
path = Path(__file__).resolve().parents[1] / "data" / "manifests" / f"split-{GENERATOR_VERSION}.yaml"
path.write_text(yaml.safe_dump(out, sort_keys=False), encoding="utf-8")
print(path.read_text(encoding="utf-8"))
print("sha256", hashlib.sha256(path.read_bytes()).hexdigest())
