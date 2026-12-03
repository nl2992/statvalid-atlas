"""Local provider: a model served by Ollama on 127.0.0.1 (no network beyond localhost).

The model_id pins everything that changes the output: Ollama tag, weights digest and quantisation (from
/api/show). Decoding is greedy with a fixed seed and a token cap. The provider sees only the prompt string.
"""
from __future__ import annotations

import json
import time
import urllib.request

from statvalid.providers import Provider

HOST = "http://127.0.0.1:11434"


def _post(path: str, body: dict, timeout: float = 300.0) -> dict:
    req = urllib.request.Request(HOST + path, data=json.dumps(body).encode(), headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return json.loads(r.read().decode())


class OllamaProvider(Provider):
    def __init__(self, tag: str, temperature: float = 0.0, max_tokens: int = 512, seed: int = 0, num_ctx: int = 4096):
        self.tag = tag
        self.decoding = {"temperature": temperature, "max_tokens": max_tokens, "seed": seed, "num_ctx": num_ctx}
        info = _post("/api/show", {"model": tag}, timeout=30)
        det = info.get("details", {})
        tags = _get_tags()
        digest = next((m["digest"] for m in tags if m["name"] == tag), "unknown")
        self.meta = {"tag": tag, "digest": digest, "quantization": det.get("quantization_level"),
                     "parameter_size": det.get("parameter_size"), "family": det.get("family"), "format": det.get("format")}
        # Thinking models would spend the 512-token cap on hidden reasoning; switch it off and say so in the model id
        # (models without the capability keep their old id, so existing cache keys are unchanged).
        self.think_off = "thinking" in (info.get("capabilities") or [])
        self.model_id = f"ollama:{tag}@{digest[:12]}:{det.get('quantization_level')}" + (":nothink" if self.think_off else "")
        self.meta["think"] = False if self.think_off else None
        self.last = {}

    def complete(self, prompt: str) -> str:
        d = self.decoding
        t0 = time.time()
        body = {"model": self.tag, "prompt": prompt, "stream": False,
                "options": {"temperature": d["temperature"], "num_predict": d["max_tokens"],
                                                  "seed": d["seed"], "num_ctx": d["num_ctx"]}}
        if self.think_off:
            body["think"] = False
        out = _post("/api/generate", body)
        self.last = {"seconds": time.time() - t0, "prompt_tokens": out.get("prompt_eval_count"),
                     "output_tokens": out.get("eval_count"), "done_reason": out.get("done_reason")}
        return out.get("response", "")


def _get_tags() -> list[dict]:
    with urllib.request.urlopen(HOST + "/api/tags", timeout=30) as r:
        return json.loads(r.read().decode()).get("models", [])
