"""Week 2 tests: 3-layer model router with independent model lists & per-layer failover."""
import json
from pathlib import Path

import pytest

import M01_fakes as fakes
from M01_fakes import CALLS, SCRIPT
from G_api_and_model_routing.G1_api_manager import AuthError, NoProviderAvailable, ProviderTimeout, RateLimited
from H_verification_and_agents.H1_schemas import JudgePayload, PrimaryRiskPayload
from G_api_and_model_routing.G2_model_router import DEFAULT_MODELS_CONFIG, LAYERS, TieredModelRouter

K = ["sk-testkey-1111", "sk-testkey-2222"]


def _make_tiered_router(monkeypatch, layer_defs, settings=None):
    SCRIPT.clear()
    CALLS.clear()
    clock = fakes.Clock()
    cfg = {"settings": {"max_inline_wait": 0, **(settings or {})}, "layers": {}}
    for layer, models in layer_defs.items():
        entries = []
        for idx, (name, model_id, keys) in enumerate(models, start=1):
            env_name = f"KEYS_{name.upper()}"
            monkeypatch.setenv(env_name, ",".join(keys))
            entries.append(
                {
                    "name": name,
                    "type": "fake",
                    "priority": idx,
                    "keys_env": [env_name],
                    "max_retries": 1,
                    "options": {"chat_model": model_id},
                }
            )
        cfg["layers"][layer] = {"models": entries}
    return TieredModelRouter.from_dict(cfg, clock=clock, sleep=clock.sleep), clock


def test_week2_models_config_has_distinct_lists_for_all_3_layers():
    cfg = json.loads(Path(DEFAULT_MODELS_CONFIG).read_text(encoding="utf-8"))
    assert set(cfg["layers"]) == set(LAYERS)
    model_sets = {}
    for layer in LAYERS:
        models = cfg["layers"][layer]["models"]
        assert len(models) >= 4, f"{layer} should have a rich fallback list"
        model_sets[layer] = [m["options"]["chat_model"] for m in models]
    # Primary, Judge 1, and Judge 2 must each have a distinct list of models
    assert model_sets["primary"] != model_sets["judge_1"]
    assert model_sets["judge_1"] != model_sets["judge_2"]
    assert model_sets["primary"] != model_sets["judge_2"]


def test_each_layer_fails_over_across_its_own_model_list(monkeypatch):
    from G_api_and_model_routing.G1_api_manager.G1g_providers.G1g1_base import Provider, ProviderResult, register_provider

    @register_provider("fake_json_router")
    class FakeJsonRouter(Provider):
        pools = {"llm"}

        def _next(self, key):
            CALLS.append((self.name, key))
            queue = SCRIPT.get((self.name, key)) or SCRIPT.get((self.name, "*")) or []
            out = queue.pop(0) if queue else "ok"
            if isinstance(out, Exception):
                raise out
            return out

        def call(self, op, payload, api_key, timeout):
            out = self._next(api_key)
            if isinstance(out, str) and out != "ok":
                return ProviderResult({"text": out, "model": self.options["chat_model"]}, 10, 10)
            if self.name.startswith("p_"):
                txt = json.dumps(
                    {
                        "found": True,
                        "quote": "within thirty (30) days of receipt",
                        "facts": {"days": 30},
                        "rating": "Low",
                        "summary": "Client must pay within 30 days.",
                    }
                )
            else:
                txt = json.dumps(
                    {
                        "agrees_with_previous": True,
                        "reviewed_rating": "Low",
                        "quote_is_exact": True,
                        "summary_is_faithful": True,
                        "confidence": 0.95,
                    }
                )
            return ProviderResult({"text": txt, "model": self.options["chat_model"]}, 12, 15)

        def health_check(self, api_key, timeout):
            self._next(api_key)

    SCRIPT.clear()
    CALLS.clear()
    clock = fakes.Clock()
    cfg = {"settings": {"max_inline_wait": 0}, "layers": {}}
    defs = {
        "primary": [("p_m1", "small-a", K[:1]), ("p_m2", "small-b", K[1:])],
        "judge_1": [("j1_m1", "mid-a", K[:1]), ("j1_m2", "mid-b", K[1:])],
        "judge_2": [("j2_m1", "top-a", K[:1]), ("j2_m2", "top-b", K[1:])],
    }
    for layer, models in defs.items():
        entries = []
        for idx, (name, model_id, keys) in enumerate(models, start=1):
            env = f"KEYS_{name.upper()}"
            monkeypatch.setenv(env, ",".join(keys))
            entries.append(
                {
                    "name": name,
                    "type": "fake_json_router",
                    "priority": idx,
                    "keys_env": [env],
                    "max_retries": 0,
                    "options": {"chat_model": model_id},
                }
            )
        cfg["layers"][layer] = {"models": entries}

    router = TieredModelRouter.from_dict(cfg, clock=clock, sleep=clock.sleep)

    # 1. Layer 1: first model hits AuthError -> fails over to p_m2
    SCRIPT[("p_m1", K[0])] = [AuthError("bad key")]
    p_out, p_trace = router.call_structured("primary", [{"role": "user", "content": "x"}], PrimaryRiskPayload)
    assert p_out.rating == "Low"
    assert p_trace.provider == "p_m2" and p_trace.model == "small-b" and p_trace.failovers >= 1

    # 2. Layer 2 (Judge 1): first model returns malformed JSON -> fails over to j1_m2
    SCRIPT[("j1_m1", K[0])] = ["not valid json at all!"]
    j1_out, j1_trace = router.call_structured("judge_1", [{"role": "user", "content": "x"}], JudgePayload)
    assert j1_out.reviewed_rating == "Low"
    assert j1_trace.provider == "j1_m2" and j1_trace.model == "mid-b"
    assert "j1_m1:mid-a" in j1_trace.models_tried

    # 3. Layer 3 (Judge 2): first model hits RateLimited -> fails over to j2_m2
    SCRIPT[("j2_m1", K[0])] = [RateLimited("429", retry_after=60)]
    j2_out, j2_trace = router.call_structured("judge_2", [{"role": "user", "content": "x"}], JudgePayload)
    assert j2_out.reviewed_rating == "Low"
    assert j2_trace.provider == "j2_m2" and j2_trace.model == "top-b"


def test_router_raises_no_provider_when_all_models_in_layer_fail(monkeypatch):
    router, _ = _make_tiered_router(
        monkeypatch,
        {
            "primary": [("p_only", "m1", K[:1])],
            "judge_1": [("j1_only", "m2", K[:1])],
            "judge_2": [("j2_only", "m3", K[:1])],
        },
    )
    SCRIPT[("p_only", K[0])] = [ProviderTimeout("timeout"), ProviderTimeout("timeout")]
    with pytest.raises(NoProviderAvailable):
        router.call_structured("primary", [{"role": "user", "content": "x"}], PrimaryRiskPayload)
