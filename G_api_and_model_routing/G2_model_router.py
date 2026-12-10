"""Three-layer LLM router with independent fallback model lists per layer.

Layers:
  1. primary  - Fast worker models (exact quotes, initial risk rating, summary)
  2. judge_1  - 1st Judge (one capability tier higher)
  3. judge_2  - 2nd Judge (highest capability tier; resolves disputes/escalations)

Each layer owns its own distinct ordered list of (provider, model) entries backed by
K_api_manager.ApiManager. If any model/provider fails (auth error, quota, 429 rate
limit, timeout, 5xx, circuit open, OR malformed JSON / Pydantic validation error),
the router automatically fails over to the next model in that layer's list so the
operation does not stop.
"""
import json
import re
import threading
import time
from pathlib import Path
from typing import Any, Callable, Optional, Type, TypeVar

from pydantic import BaseModel, ValidationError

from G_api_and_model_routing.G1_api_manager import ApiManager, KeyVault, NoProviderAvailable, StateStore, resolve_master_key
from G_api_and_model_routing.G1_api_manager.G1b_config import parse_config
from G_api_and_model_routing.G1_api_manager.G1f_keystore import VaultError

from H_verification_and_agents.H1_schemas import LayerName, ModelCallTrace

ROOT = Path(__file__).resolve().parents[1]
DEFAULT_MODELS_CONFIG = ROOT / "config" / "week2_models.json"
LAYERS: tuple[LayerName, ...] = ("primary", "judge_1", "judge_2")

T = TypeVar("T", bound=BaseModel)


class _SharedVaultView:
    """Adapts Week 1's KeyVault so keys stored under base provider names (e.g. 'groq')
    also authenticate layer-specific specs (e.g. 'primary_groq_llama8b', 'judge1_groq_llama70b').
    """

    def __init__(self, vault: KeyVault, alias_map: dict[str, str]):
        self._vault = vault
        self._alias_map = alias_map

    def load_all(self):
        raw = self._vault.load_all()
        expanded = {}
        for kid, (prov, label, secret) in raw.items():
            expanded[kid] = (prov, label, secret)
            for spec_name, base_prov in self._alias_map.items():
                if prov == base_prov:
                    expanded[f"{spec_name}::{kid}"] = (spec_name, label, secret)
        return expanded


def _extract_json_object(raw_text: str) -> Any:
    """Extract a JSON object from LLM output, tolerating markdown fences or surrounding text."""
    text = (raw_text or "").strip()
    if not text:
        raise ValueError("Empty LLM response")
    # Strip markdown code fences if present
    fence = re.search(r"```(?:json)?\s*([\s\S]*?)```", text, re.IGNORECASE)
    if fence:
        text = fence.group(1).strip()
    try:
        return json.loads(text)
    except json.JSONDecodeError:
        pass
    # Fallback: locate outermost {...}
    start = text.find("{")
    end = text.rfind("}")
    if start != -1 and end > start:
        return json.loads(text[start : end + 1])
    raise ValueError(f"Response is not valid JSON: {text[:160]!r}")


def _build_layer_config(settings: dict[str, Any], models: list[dict[str, Any]]) -> dict[str, Any]:
    """Convert one layer's model list into an ApiManager-compatible config dict."""
    entries = []
    for idx, m in enumerate(models):
        entry = dict(m)
        entry.pop("vault_provider", None)
        entry.setdefault("priority", idx + 1)
        entries.append(entry)
    return {"settings": dict(settings), "pools": {"llm": entries}}


def _infer_base_provider(entry: dict[str, Any]) -> str:
    """Infer base provider name in KeyVault ('groq', 'gemini', 'openai', 'anthropic')."""
    if entry.get("vault_provider"):
        return entry["vault_provider"]
    keys_env = " ".join(entry.get("keys_env", [])).lower()
    if "groq" in keys_env:
        return "groq"
    if "gemini" in keys_env:
        return "gemini"
    if "anthropic" in keys_env:
        return "anthropic"
    if "openai" in keys_env:
        return "openai"
    return entry.get("type", "")


class TieredModelRouter:
    """Routes structured LLM calls to one of 3 independent model layers with failover."""

    def __init__(
        self,
        config_data: dict[str, Any],
        store_factory: Optional[Callable[[LayerName], StateStore]] = None,
        vault: Optional[KeyVault] = None,
        clock: Callable[[], float] = time.time,
        sleep: Callable[[float], None] = time.sleep,
    ):
        self.config_data = config_data
        self.settings = config_data.get("settings", {})
        self.clock = clock
        self.managers: dict[LayerName, ApiManager] = {}
        self._locks: dict[LayerName, threading.RLock] = {layer: threading.RLock() for layer in LAYERS}
        self._layer_models: dict[LayerName, list[dict[str, Any]]] = {}

        layers_cfg = config_data.get("layers", {})
        for layer in LAYERS:
            if layer not in layers_cfg:
                raise ValueError(f"Missing layer {layer!r} in week2 models config")
            models = list(layers_cfg[layer].get("models", []))
            if not models:
                raise ValueError(f"Layer {layer!r} must define at least one model")
            self._layer_models[layer] = models

            alias_map = {m["name"]: _infer_base_provider(m) for m in models}
            layer_vault = _SharedVaultView(vault, alias_map) if vault is not None else None
            store = store_factory(layer) if store_factory else StateStore(":memory:")
            parsed = parse_config(_build_layer_config(self.settings, models))
            self.managers[layer] = ApiManager(parsed, store=store, vault=layer_vault, clock=clock, sleep=sleep)

    @classmethod
    def from_files(
        cls,
        config_path: str | Path = DEFAULT_MODELS_CONFIG,
        state_dir: str | Path = ROOT / "data" / "state",
        use_vault: bool = True,
    ) -> "TieredModelRouter":
        config_data = json.loads(Path(config_path).read_text(encoding="utf-8"))
        state_dir = Path(state_dir)
        state_dir.mkdir(parents=True, exist_ok=True)
        vault = None
        if use_vault:
            try:
                main_store = StateStore(state_dir / "api_manager.db")
                vault = KeyVault(main_store, resolve_master_key())
            except VaultError:
                vault = None
        return cls(
            config_data=config_data,
            store_factory=lambda layer: StateStore(state_dir / f"week2_{layer}.db"),
            vault=vault,
        )

    @classmethod
    def from_dict(
        cls,
        config_data: dict[str, Any],
        clock: Callable[[], float] = time.time,
        sleep: Callable[[float], None] = time.sleep,
    ) -> "TieredModelRouter":
        return cls(
            config_data=config_data,
            store_factory=lambda _layer: StateStore(":memory:"),
            vault=None,
            clock=clock,
            sleep=sleep,
        )

    def model_list(self, layer: LayerName) -> list[dict[str, Any]]:
        """Return ordered model specs configured for a given layer."""
        return [
            {
                "name": m["name"],
                "type": m["type"],
                "priority": m.get("priority", i + 1),
                "model": m.get("options", {}).get("chat_model", ""),
                "enabled": m.get("enabled", True),
            }
            for i, m in enumerate(self._layer_models[layer])
        ]

    def call_structured(
        self,
        layer: LayerName,
        messages: list[dict[str, str]],
        schema_cls: Type[T],
        *,
        system: Optional[str] = None,
        temperature: float = 0.0,
        max_tokens: int = 900,
        job_id: Optional[str] = None,
    ) -> tuple[T, ModelCallTrace]:
        """Call the given layer's model list and validate output against `schema_cls`.

        Automatically fails over across models in the layer on BOTH provider errors
        (rate limits, timeouts, quota, auth, 5xx) AND invalid JSON / schema outputs.
        """
        mgr = self.managers[layer]
        payload: dict[str, Any] = {
            "messages": messages,
            "temperature": temperature,
            "max_tokens": max_tokens,
            "json_mode": True,
        }
        if system:
            payload["system"] = system

        models_tried: list[str] = []
        parse_errors: list[str] = []
        total_failovers = 0
        total_tokens_in = 0
        total_tokens_out = 0
        total_latency_ms = 0.0

        with self._locks[layer]:
            disabled_for_call: list[str] = []
            try:
                while True:
                    # Only specs still enabled for this call can be chosen
                    remaining_enabled = [
                        s for s in mgr.specs.values() if s.pool == "llm" and s.enabled
                    ]
                    if not remaining_enabled:
                        raise NoProviderAvailable(
                            f"All models in layer '{layer}' failed or produced invalid output",
                            pool="llm",
                            details=parse_errors[-5:],
                        )

                    try:
                        res = mgr.call("llm", "chat", payload, job_id=job_id)
                    except NoProviderAvailable as err:
                        if parse_errors:
                            raise NoProviderAvailable(
                                f"All models in layer '{layer}' failed (API or schema validation)",
                                pool="llm",
                                retry_after=err.retry_after,
                                details=[*err.details, *parse_errors][-5:],
                            ) from err
                        raise

                    spec = mgr.specs[res.provider]
                    model_name = (
                        res.data.get("model")
                        if isinstance(res.data, dict) and res.data.get("model")
                        else spec.options.get("chat_model", res.provider)
                    )
                    models_tried.append(f"{res.provider}:{model_name}")
                    total_failovers += res.failovers
                    total_tokens_in += res.tokens_in
                    total_tokens_out += res.tokens_out
                    total_latency_ms += res.latency_ms

                    raw_text = res.data.get("text", "") if isinstance(res.data, dict) else str(res.data)
                    try:
                        parsed_json = _extract_json_object(raw_text)
                        validated = schema_cls.model_validate(parsed_json)
                        trace = ModelCallTrace(
                            layer=layer,
                            provider=res.provider,
                            model=str(model_name),
                            key_id=res.key_id,
                            latency_ms=round(total_latency_ms, 2),
                            tokens_in=total_tokens_in,
                            tokens_out=total_tokens_out,
                            failovers=total_failovers + max(len(models_tried) - 1, 0),
                            cached=False,
                            models_tried=models_tried,
                        )
                        return validated, trace
                    except (ValueError, json.JSONDecodeError, ValidationError) as err:
                        parse_errors.append(f"{res.provider}({model_name}): {type(err).__name__}: {err}")
                        mgr.store.log_event(
                            "schema_failover",
                            f"layer={layer} {res.provider} invalid output; trying next model",
                            level="warn",
                            pool="llm",
                            provider=res.provider,
                            job_id=job_id,
                        )
                        # Exclude this model for the rest of this call and try the next model in this layer
                        spec.enabled = False
                        disabled_for_call.append(res.provider)
            finally:
                for pname in disabled_for_call:
                    mgr.specs[pname].enabled = True

    def layer_available(self, layer: LayerName) -> bool:
        return self.managers[layer].pool_available("llm")

    def snapshot(self) -> dict[str, Any]:
        return {layer: self.managers[layer].snapshot()["llm"] for layer in LAYERS}
