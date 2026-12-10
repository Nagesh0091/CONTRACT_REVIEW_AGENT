"""A scriptable fake provider + manager factory for failover tests (no network)."""
import numpy as np

from G_api_and_model_routing.G1_api_manager import ApiManager, StateStore
from G_api_and_model_routing.G1_api_manager.G1g_providers.G1g1_base import Provider, ProviderResult, register_provider

SCRIPT = {}      # (provider_name, key_or_None) -> list of outcomes: Exception instance or "ok"
CALLS = []       # (provider_name, key_or_None)


@register_provider("fake")
class Fake(Provider):
    pools = {"llm", "embeddings", "ocr", "document"}

    def __init__(self, spec):
        super().__init__(spec)
        self.requires_key = spec.options.get("needs_key", True)

    def _next(self, key):
        CALLS.append((self.name, key))
        queue = SCRIPT.get((self.name, key)) or SCRIPT.get((self.name, "*")) or []
        out = queue.pop(0) if queue else "ok"
        if isinstance(out, Exception):
            raise out
        return out

    def call(self, op, payload, api_key, timeout):
        self._next(api_key)
        if op == "embed":
            dim = self.spec.options.get("dim", 8)
            vecs = []
            for t in payload["texts"]:
                v = np.zeros(dim)
                for w in t.lower().split():
                    v[hash((self.name, w)) % dim] += 1      # deterministic per provider
                vecs.append(v.tolist())
            return ProviderResult({"vectors": vecs, "model": f"fake-{dim}"}, 1, 0)
        return ProviderResult({"text": f"answer from {self.name}"}, 5, 7)

    def health_check(self, api_key, timeout):
        self._next(api_key)


class Clock:
    def __init__(self, t=1_800_000_000.0):
        self.t, self.slept = t, []

    def __call__(self):
        return self.t

    def sleep(self, s):
        self.slept.append(s)
        self.t += s

    def advance(self, s):
        self.t += s


def make_manager(providers, monkeypatch=None, settings=None, clock=None, store=None):
    """providers: list of (pool, name, priority, [keys], extra_spec_dict)"""
    SCRIPT.clear()
    CALLS.clear()
    clock = clock or Clock()
    cfg = {"settings": {"max_inline_wait": 0, **(settings or {})}, "pools": {}}
    for pool, name, prio, keys, extra in providers:
        entry = {"name": name, "type": "fake", "priority": prio, "keys_env": [f"KEYS_{name.upper()}"],
                 "max_retries": 2, **extra}
        cfg["pools"].setdefault(pool, []).append(entry)
        if monkeypatch is not None:
            monkeypatch.setenv(f"KEYS_{name.upper()}", ",".join(keys))
    mgr = ApiManager.from_dict(cfg, store=store or StateStore(":memory:"), clock=clock, sleep=clock.sleep)
    return mgr, clock


@register_provider("fake_parser")
class FakeParser(Fake):
    """Scriptable outages, but parses with the real parser when it succeeds."""
    pools = {"document"}

    def call(self, op, payload, api_key, timeout):
        self._next(api_key)
        from A_parsing import A2_file_parser as file_parser
        return ProviderResult(file_parser.parse_file(payload["path"], enable_ocr=False))
