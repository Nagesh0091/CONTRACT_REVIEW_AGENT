"""Real provider classes against a stubbed HTTP layer (no network, no keys)."""
import pytest
import requests

from G_api_and_model_routing.G1_api_manager import ApiManager, AuthError, QuotaExhausted, RateLimited, ProviderTimeout, ProviderUnavailable, BadRequest, StateStore
from G_api_and_model_routing.G1_api_manager.G1g_providers import G1g2_http_utils as http_utils
from G_api_and_model_routing.G1_api_manager.G1g_providers.G1g1_base import PROVIDER_TYPES, load_builtin_providers
from G_api_and_model_routing.G1_api_manager.G1b_config import ProviderSpec

load_builtin_providers()


class Resp:
    def __init__(self, status=200, body=None, headers=None, text=""):
        self.status_code, self._b, self.headers, self.text = status, body, headers or {}, text or str(body)

    def json(self):
        return self._b


def stub(monkeypatch, resp):
    seen = {}

    def fake(method, url, **kw):
        seen.update(method=method, url=url, **kw)
        if isinstance(resp, Exception):
            raise resp
        return resp
    monkeypatch.setattr(requests, "request", fake)
    return seen


@pytest.mark.parametrize("status,body,headers,exc", [
    (401, "bad key", {}, AuthError), (403, "forbidden", {}, AuthError), (402, "pay", {}, QuotaExhausted),
    (429, "insufficient_quota: you exceeded your current quota", {}, QuotaExhausted),
    (429, "slow down", {"Retry-After": "12"}, RateLimited), (503, "x", {}, ProviderUnavailable),
    (504, "x", {}, ProviderTimeout), (400, "too long", {}, BadRequest)])
def test_http_status_mapping(monkeypatch, status, body, headers, exc):
    stub(monkeypatch, Resp(status, headers=headers, text=body))
    with pytest.raises(exc) as e:
        http_utils.request("GET", "http://x")
    if headers.get("Retry-After"):
        assert e.value.retry_after == 12


def test_network_errors_mapped(monkeypatch):
    stub(monkeypatch, requests.Timeout())
    with pytest.raises(ProviderTimeout):
        http_utils.request("GET", "http://x")
    stub(monkeypatch, requests.ConnectionError())
    with pytest.raises(ProviderUnavailable):
        http_utils.request("GET", "http://x")


def spec(type_, pool, **options):
    return ProviderSpec(name="p", type=type_, pool=pool, options=options)


def test_openai_compatible_chat_and_embed(monkeypatch):
    p = PROVIDER_TYPES["openai_compatible"](spec("openai_compatible", "llm", base_url="https://api.groq.com/openai/v1",
                                                  chat_model="m", embedding_model="e"))
    seen = stub(monkeypatch, Resp(200, {"choices": [{"message": {"content": "hello"}}], "model": "m",
                                        "usage": {"prompt_tokens": 3, "completion_tokens": 2}},
                                  {"x-ratelimit-remaining-requests": "99"}))
    r = p.call("chat", {"messages": [{"role": "user", "content": "hi"}], "system": "s", "json_mode": True}, "sk-secretkey123", 5)
    assert r.data["text"] == "hello" and (r.tokens_in, r.tokens_out) == (3, 2) and r.meta == {"remaining": "99"}
    assert seen["url"] == "https://api.groq.com/openai/v1/chat/completions"
    assert seen["headers"]["Authorization"] == "Bearer sk-secretkey123"
    assert seen["json"]["messages"][0] == {"role": "system", "content": "s"}
    stub(monkeypatch, Resp(200, {"data": [{"index": 1, "embedding": [0, 1]}, {"index": 0, "embedding": [1, 0]}]}))
    assert p.call("embed", {"texts": ["a", "b"]}, "k" * 10, 5).data["vectors"] == [[1, 0], [0, 1]]


def test_anthropic_and_gemini_request_shapes(monkeypatch):
    a = PROVIDER_TYPES["anthropic"](spec("anthropic", "llm", chat_model="claude-haiku-5-5"))
    seen = stub(monkeypatch, Resp(200, {"content": [{"type": "text", "text": "ok"}], "usage": {"input_tokens": 4, "output_tokens": 1}}))
    assert a.call("chat", {"messages": [{"role": "user", "content": "x"}], "system": "s"}, "sk-ant-123456", 5).data["text"] == "ok"
    assert seen["headers"]["x-api-key"] == "sk-ant-123456" and seen["json"]["system"] == "s"
    g = PROVIDER_TYPES["gemini"](spec("gemini", "llm", chat_model="gm", embedding_model="em"))
    seen = stub(monkeypatch, Resp(200, {"candidates": [{"content": {"parts": [{"text": "hi"}]}}], "usageMetadata": {"promptTokenCount": 2}}))
    assert g.call("chat", {"messages": [{"role": "assistant", "content": "x"}]}, "AIza" + "x" * 30, 5).data["text"] == "hi"
    assert seen["json"]["contents"][0]["role"] == "model" and "key=" not in seen["url"]   # key in header, not URL


def test_ollama_needs_no_key_and_down_means_unavailable(monkeypatch):
    o = PROVIDER_TYPES["ollama"](spec("ollama", "llm", chat_model="m"))
    assert o.requires_key is False
    stub(monkeypatch, requests.ConnectionError())
    with pytest.raises(ProviderUnavailable):
        o.health_check(None, 3)


def test_generic_http_reads_nested_text(monkeypatch, tmp_path):
    f = tmp_path / "a.pdf"; f.write_bytes(b"%PDF-1.4")
    g = PROVIDER_TYPES["generic_http"](spec("generic_http", "document", url="https://svc/parse",
                                             response_text_path="pages.0.text", auth_header="X-Key", auth_prefix=""))
    seen = stub(monkeypatch, Resp(200, {"pages": [{"text": "contract text"}]}))
    r = g.call("parse", {"path": str(f)}, "secretsecret1", 5)
    assert r.data["content"][0]["text"] == "contract text" and seen["headers"]["X-Key"] == "secretsecret1"
    stub(monkeypatch, Resp(200, {"nope": 1}))
    with pytest.raises(BadRequest):
        g.call("parse", {"path": str(f)}, "secretsecret1", 5)


def test_example_config_is_valid_and_has_all_four_pools():
    from pathlib import Path
    from G_api_and_model_routing.G1_api_manager.G1b_config import load_config
    cfg = load_config(Path(__file__).resolve().parents[1] / "config/providers.example.json")
    assert {s.pool for s in cfg["providers"]} == {"llm", "embeddings", "ocr", "document"}
    mgr = ApiManager(cfg, StateStore(":memory:"))
    assert mgr.pool_available("document") and mgr.pool_available("ocr")     # local providers need no key
