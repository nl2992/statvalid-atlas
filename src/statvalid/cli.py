"""Minimal CLI. Inference runs go through scripts/run_pilot.py; this only inspects the task grid and split."""
from __future__ import annotations

import collections

import typer

from statvalid.generators.families import GENERATOR_VERSION, generate_all

app = typer.Typer(help="StatValid Atlas", no_args_is_help=True)


@app.callback()
def main() -> None:
    """StatValid Atlas."""


@app.command()
def info() -> None:
    """Print generator version and task / pair / lineage counts (no model calls)."""
    pairs = generate_all()
    typer.echo(f"generator {GENERATOR_VERSION}: {len(pairs)} tasks, "
               f"{len({t.pair_id for _, t in pairs})} pairs, {len({t.lineage_id for _, t in pairs})} lineages")
    for m, n in collections.Counter(tk.mechanism for tk, t in pairs).items():
        typer.echo(f"  {m}: {n}")


if __name__ == "__main__":
    app()
