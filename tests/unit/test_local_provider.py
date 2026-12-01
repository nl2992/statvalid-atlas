"""OllamaProvider with the HTTP layer mocked (CI has no network or model)."""
import json

from statvalid.providers import cache_key, local


class _Resp:
    def __init__(self, obj):
        self.obj = obj

    def read(self):
        return json.dumps(self.obj).encode()

    def __enter__(self):
        return self

    def __exit__(self, *a):
        return False


def fake_urlopen(req, timeout=None):
    url = req if isinstance(req, str) else req.full_url
    if url.endswith("/api/tags"):
        return _Resp({"models": [{"name": "m:3b", "digest": "abc123def4567890"}]})
    body = json.loads(req.data.decode())
    if url.endswith("/api/show"):
        return _Resp({"details": {"quantization_level": "Q4_K_M", "parameter_size": "3.2B", "family": "llama", "format": "gguf"}})
    assert url.endswith("/api/generate") and body["options"]["temperature"] == 0.0 and body["options"]["seed"] == 0
    return _Resp({"response": '{"answer": "1"}', "eval_count": 7, "prompt_eval_count": 50, "done_reason": "stop"})


def test_model_id_pins_digest_and_quant(monkeypatch):
    monkeypatch.setattr(local.urllib.request, "urlopen", fake_urlopen)
    p = local.OllamaProvider("m:3b")
    assert p.model_id == "ollama:m:3b@abc123def456:Q4_K_M"
    assert p.complete("hi") == '{"answer": "1"}' and p.last["output_tokens"] == 7
    q = local.OllamaProvider("m:3b", max_tokens=256)
    assert cache_key(p, "hi") != cache_key(q, "hi")          # decoding is part of the cache key
