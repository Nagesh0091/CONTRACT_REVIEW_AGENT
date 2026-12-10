"""Provider configuration (config/providers.json). Secrets are NOT in this file; it only
names the environment variables that hold them."""
import json
from dataclasses import dataclass, field
from pathlib import Path

POOLS = ("llm", "embeddings", "ocr", "document")


@dataclass
class ProviderSpec:
    name: str
    type: str
    pool: str
    priority: int = 100                 # lower number = tried first
    enabled: bool = True
    keys_env: list = field(default_factory=list)   # env vars holding comma-separated keys
    use_vault: bool = True              # also use vault keys whose provider == name
    timeout: float = 30.0
    max_retries: int = 2                # extra tries on timeout / 5xx before failing over
    limits: dict = field(default_factory=dict)     # {"rpm":..., "rpd":..., "tpd":...} per key
    options: dict = field(default_factory=dict)    # provider-specific (base_url, model, ...)


DEFAULT_SETTINGS = {
    "failure_threshold": 2,        # failed retry-sequences before a provider circuit opens
    "circuit_base_cooldown": 30,   # seconds; doubles each time it re-opens
    "circuit_max_cooldown": 900,
    "rate_limit_cooldown": 30,
    "quota_retry_seconds": 600,
    "invalid_recheck_seconds": 3600,
    "backoff_base": 0.5,
    "backoff_cap": 20,
    "max_inline_wait": 5,          # wait up to this long for a key whose rpm window frees up
    "monitor_interval": 20,
}


def load_config(path="config/providers.json"):
    data = json.loads(Path(path).read_text(encoding="utf-8"))
    return parse_config(data)


def parse_config(data):
    settings = {**DEFAULT_SETTINGS, **data.get("settings", {})}
    specs, seen = [], set()
    for pool, entries in data.get("pools", {}).items():
        if pool not in POOLS:
            raise ValueError(f"Unknown pool {pool!r}. Use one of {POOLS}")
        for entry in entries:
            entry = dict(entry)
            spec = ProviderSpec(pool=pool, **entry)
            if spec.name in seen:
                raise ValueError(f"Duplicate provider name {spec.name!r}")
            seen.add(spec.name)
            specs.append(spec)
    return {"settings": settings, "providers": specs, "modules": data.get("modules", [])}
