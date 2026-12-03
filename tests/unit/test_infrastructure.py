import json
from collections import defaultdict

import pytest
import yaml
from pathlib import Path
from typer.testing import CliRunner

from statvalid.cli import app
from statvalid.generators.families import GENERATOR_VERSION, generate_all
from statvalid.providers import MockProvider
from statvalid.runner import CallCapExceeded, run

ROOT = Path(__file__).resolve().parents[2]


def test_lineage_and_pair_structure():
    pairs = generate_all()
    assert len({t.lineage_id for _, t in pairs}) == 30
    assert len({t.pair_id for _, t in pairs}) == 60
    by_pair = defaultdict(set)
    for _, t in pairs:
        by_pair[t.pair_id].add(t.condition)
    assert all(c == {"fault", "valid_control"} for c in by_pair.values())


def test_lineage_never_crosses_split():
    split = yaml.safe_load((ROOT / "data/manifests" / f"split-{GENERATOR_VERSION}.yaml").read_text())["split"]
    seen = defaultdict(set)
    for _, t in generate_all():
        mech, dom = t.lineage_id.split("-", 1)
        seen[t.lineage_id].add(split[mech][dom])
    assert all(len(v) == 1 for v in seen.values())


def test_ids_not_in_prompts():
    from statvalid.rendering import VIEWS, render
    for task, t in generate_all()[:12]:
        for v in VIEWS:
            assert t.lineage_id not in render(task, v, 0) and t.pair_id not in render(task, v, 0)


def test_cap_cannot_be_exceeded_and_resume_does_not_duplicate(tmp_path):
    led = tmp_path / "ledger.jsonl"
    with pytest.raises(CallCapExceeded):
        run(MockProvider("careful"), draws=100, mechanisms=["multiplicity"], cache_path=led, max_calls=10)
    assert len(led.read_text().splitlines()) == 10
    with pytest.raises(CallCapExceeded):                 # resume: prior attempts count, cached ones are free
        run(MockProvider("careful"), draws=100, mechanisms=["multiplicity"], cache_path=led, max_calls=15)
    lines = [json.loads(x) for x in led.read_text().splitlines()]
    assert len(lines) == 15 and len({r["key"] for r in lines}) == 15


class Flaky(MockProvider):
    def complete(self, prompt):
        raise TimeoutError("boom")


def test_transport_error_logged_counts_and_not_cached(tmp_path):
    led = tmp_path / "l.jsonl"
    with pytest.raises(TimeoutError):
        run(Flaky("careful"), draws=100, mechanisms=["multiplicity"], cache_path=led)
    rec = json.loads(led.read_text().splitlines()[0])
    assert rec["status"] == "error" and "text" not in rec
    with pytest.raises(CallCapExceeded):                 # the failed attempt still counts toward the cap
        run(MockProvider("careful"), draws=100, mechanisms=["multiplicity"], cache_path=led, max_calls=1)


def test_cli_info():
    r = CliRunner().invoke(app, ["info"])
    assert r.exit_code == 0 and "30 lineages" in r.output


def test_run_id_is_date_free_and_config_bound(monkeypatch):
    import time
    from statvalid.freeze import run_id
    a = run_id("p1", b"cfg")
    monkeypatch.setattr(time, "strftime", lambda *x: "29990101")
    assert run_id("p1", b"cfg") == a and run_id("p1", b"cfg2") != a
