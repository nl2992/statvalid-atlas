"""Hash of every prompt the pilot can emit (all tasks x views x variants, plus the extraction template), so a
frozen config can pin the exact prompt text."""
from __future__ import annotations

import hashlib

from statvalid.generators.families import generate_all
from statvalid.rendering import VIEWS, render, render_extraction


def prompt_hash() -> str:
    h = hashlib.sha256()
    for t, _ in generate_all():
        for v in VIEWS:
            for var in ((0, 1) if v == "recognition" else (0,)):
                h.update(render(t, v, var).encode())
        h.update(render_extraction(t, "<plan>").encode())
    return h.hexdigest()


def run_id(name: str, config_bytes: bytes) -> str:
    """Date-free, so a resumed run lands on the same ledger and the attempt cap carries over."""
    return f"{name}-{hashlib.sha256(config_bytes).hexdigest()[:8]}"
