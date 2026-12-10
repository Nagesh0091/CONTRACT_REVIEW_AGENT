"""Central API manager: provider-agnostic calls with key rotation, retries, failover and recovery.

    from api_manager import ApiManager
    mgr = ApiManager.from_files("config/providers.json")
    out = mgr.call("llm", "chat", {"messages": [{"role": "user", "content": "hi"}]})
    out.data["text"], out.provider

What happens on a call (per pool, candidates ordered by priority, then least-recently-used key):
  AuthError       -> key marked invalid (re-checked hourly)           -> next key / provider
  QuotaExhausted  -> key parked until quota resets                     -> next key / provider
  RateLimited     -> key cooled down (Retry-After honoured)            -> next key / provider
  Timeout / 5xx   -> retried with exponential backoff + jitter, then provider failure counted;
                     circuit opens after N failures                    -> next provider
  BadRequest      -> not the key's fault; try another provider once
A background monitor probes parked keys / open circuits and restores them when they recover.
"""
import threading
import time
from dataclasses import dataclass
from datetime import datetime, timezone

from . import G1f_keystore as keystore
from .G1b_config import load_config, parse_config, POOLS
from .G1a_errors import (ApiError, AuthError, BadRequest, NoProviderAvailable, ProviderTimeout,
                       ProviderUnavailable, QuotaExhausted, RateLimited)
from .G1g_providers.G1g1_base import POOL_OPS, PROVIDER_TYPES, load_builtin_providers
from .G1e_redaction import fingerprint, install_log_filter, mask, redact, register_secret
from .G1d_retry import backoff_delay
from .G1c_state import StateStore


@dataclass
class CallResult:
    data: object
    provider: str
    key_id: str
    latency_ms: float
    tokens_in: int = 0
    tokens_out: int = 0
    failovers: int = 0


class ApiManager:
    def __init__(self, config, store=None, vault=None, clock=time.time, sleep=time.sleep):
        install_log_filter()
        load_builtin_providers(config.get("modules", ()))
        self.settings, self.specs = config["settings"], {s.name: s for s in config["providers"]}
        self.store = store or StateStore()
        self.vault, self.clock, self.sleep = vault, clock, sleep
        self._secrets = {}                     # key_id -> secret, memory only
        self._monitor, self._stop = None, threading.Event()
        self.providers = {}
        for spec in self.specs.values():
            cls = PROVIDER_TYPES.get(spec.type)
            if cls is None:
                raise ValueError(f"{spec.name}: unknown provider type {spec.type!r}. Known: {sorted(PROVIDER_TYPES)}")
            if spec.pool not in cls.pools:
                raise ValueError(f"{spec.name}: type {spec.type!r} cannot serve pool {spec.pool!r}")
            self.providers[spec.name] = cls(spec)
        self.reload_keys()

    # ------------------------------------------------------------ construction
    @classmethod
    def from_files(cls, config_path="config/providers.json", db_path="data/state/api_manager.db", use_vault=True):
        store = StateStore(db_path)
        vault = None
        if use_vault:
            try:
                vault = keystore.KeyVault(store, keystore.resolve_master_key())
            except keystore.VaultError:
                vault = None                      # env-only mode
        return cls(load_config(config_path), store, vault)

    @classmethod
    def from_dict(cls, data, **kw):
        return cls(parse_config(data), **kw)

    # ------------------------------------------------------------ keys
    def reload_keys(self):
        """(Re)read keys from environment variables and the vault. Call after adding a key."""
        vault_keys = self.vault.load_all() if self.vault else {}
        self._secrets = {}
        for spec in self.specs.values():
            found = [("env", None, s) for s in keystore.keys_from_env(spec.keys_env)]
            if spec.use_vault:
                found += [("vault", lbl, sec) for kid, (prov, lbl, sec) in vault_keys.items() if prov == spec.name]
            for source, label, secret in found:
                register_secret(secret)
                fp = fingerprint(secret)
                key_id = f"{spec.name}:{fp}"
                self._secrets[key_id] = secret
                if self.store.key_state(key_id) is None:
                    self.store.upsert("key_state", "key_id", key_id, provider=spec.name, source=source,
                                      fingerprint=fp, masked=mask(secret), label=label or "")
        known = set(self._secrets)
        for row in self.store.query("SELECT key_id FROM key_state"):      # removed keys disappear
            if row["key_id"] not in known:
                self.store.execute("DELETE FROM key_state WHERE key_id=?", (row["key_id"],))

    def _keys_of(self, name):
        return [k for k in self._secrets if k.startswith(name + ":")]

    # ------------------------------------------------------------ availability
    def _now(self):
        return self.clock()

    def _day_start(self, now):
        d = datetime.fromtimestamp(now, timezone.utc)
        return d.replace(hour=0, minute=0, second=0, microsecond=0).timestamp()

    def _next_day(self, now):
        return self._day_start(now) + 86400

    def _provider_ok(self, spec, now):
        ps = self.store.provider_state(spec.name)
        return spec.enabled and not ps["admin_disabled"] and not (ps["status"] == "open" and now < ps["open_until"])

    def _key_wait(self, spec, ks, now):
        """None if the key is usable now, else seconds until it may be (inf = needs a probe)."""
        if ks["admin_disabled"]:
            return float("inf")
        if ks["status"] == "invalid":
            return float("inf")
        if ks["status"] in ("exhausted", "rate_limited") and now < ks["cooldown_until"]:
            return ks["cooldown_until"] - now
        lim, key_id = spec.limits, ks["key_id"]
        if lim.get("rpm") and self.store.count_calls(key_id, now - 60) >= lim["rpm"]:
            return 60.0
        if lim.get("rpd") and self.store.count_calls(key_id, self._day_start(now)) >= lim["rpd"]:
            return self._next_day(now) - now
        if lim.get("tpd") and self.store.sum_tokens(key_id, self._day_start(now)) >= lim["tpd"]:
            return self._next_day(now) - now
        return None

    def _candidates(self, pool, exclude=(), prefer=None):
        now, out, soonest = self._now(), [], None
        specs = sorted((s for s in self.specs.values() if s.pool == pool), key=lambda s: s.priority)
        if prefer:
            specs.sort(key=lambda s: s.name != prefer)       # stable: preferred first
        for spec in specs:
            if not self._provider_ok(spec, now):
                continue
            if not self.providers[spec.name].requires_key:
                if (spec.name, None) not in exclude:
                    out.append((spec, None))
                continue
            usable = []
            for kid in self._keys_of(spec.name):
                ks = self.store.key_state(kid)
                if ks is None:
                    continue
                wait = self._key_wait(spec, ks, now)
                if wait is None:
                    if (spec.name, kid) not in exclude:
                        usable.append(ks)
                elif wait != float("inf"):
                    soonest = wait if soonest is None else min(soonest, wait)
            usable.sort(key=lambda ks: ks["last_used"])          # round-robin: least recently used first
            out += [(spec, ks["key_id"]) for ks in usable]
        return out, soonest

    # ------------------------------------------------------------ the call
    def call(self, pool, op=None, payload=None, *, timeout=None, prefer=None, job_id=None):
        op = op or POOL_OPS[pool]
        tried, failovers, errors, first = set(), 0, [], None
        while True:
            cands, soonest = self._candidates(pool, tried, prefer)
            if not cands:
                if soonest is not None and soonest <= self.settings["max_inline_wait"] and not tried:
                    self.sleep(soonest + 0.05)
                    continue
                self.store.log_event("no_provider", f"pool={pool}", level="error", pool=pool, job_id=job_id)
                only_bad = errors and all(isinstance(e, BadRequest) for e in errors)
                if only_bad:
                    raise errors[-1]
                raise NoProviderAvailable(f"No available provider in pool '{pool}'", pool=pool,
                                          retry_after=soonest or self._earliest_recovery(pool),
                                          details=[redact(str(e)) for e in errors[-5:]])
            spec, key_id = cands[0]
            if first is None:
                first = spec.name
            elif spec.name != first and failovers == 0:
                pass
            try:
                res = self._attempt(spec, key_id, op, payload, timeout, job_id)
                if spec.name != first or failovers:
                    self.store.log_event("failover", f"{first} -> {spec.name}", pool=pool, provider=spec.name,
                                         key_id=key_id, job_id=job_id)
                res.failovers = failovers
                return res
            except ApiError as err:
                errors.append(err)
                tried.add((spec.name, key_id))
                if isinstance(err, BadRequest):
                    tried |= {(spec.name, k) for k in self._keys_of(spec.name)} | {(spec.name, None)}
                if len({s for s, _ in tried}) > 1 or failovers:
                    failovers += 1
                elif cands[1:] and cands[1][0].name != spec.name:
                    failovers += 1

    def _earliest_recovery(self, pool):
        now, times = self._now(), []
        for spec in self.specs.values():
            if spec.pool != pool:
                continue
            ps = self.store.provider_state(spec.name)
            if ps["status"] == "open":
                times.append(max(ps["open_until"] - now, 1))
            for kid in self._keys_of(spec.name):
                ks = self.store.key_state(kid)
                if ks["status"] in ("exhausted", "rate_limited"):
                    times.append(max(ks["cooldown_until"] - now, 1))
        return min(times) if times else None

    def _attempt(self, spec, key_id, op, payload, timeout, job_id):
        provider, secret = self.providers[spec.name], self._secrets.get(key_id)
        timeout = timeout or spec.timeout
        last = None
        for attempt in range(spec.max_retries + 1):
            t0 = self._now()
            try:
                result = provider.call(op, payload, secret, timeout)
            except (ProviderTimeout, ProviderUnavailable) as err:
                last = err
                self._record(spec, key_id, op, t0, ok=False, err=err, job_id=job_id)
                if attempt < spec.max_retries:
                    delay = backoff_delay(attempt, self.settings["backoff_base"], self.settings["backoff_cap"],
                                          retry_after=err.retry_after)
                    self.store.log_event("retry", f"{type(err).__name__} attempt {attempt + 1}; wait {delay:.1f}s",
                                         level="warn", pool=spec.pool, provider=spec.name, key_id=key_id, job_id=job_id)
                    self.sleep(delay)
                    continue
                self._provider_failed(spec, err, job_id)
                raise
            except ApiError as err:
                self._record(spec, key_id, op, t0, ok=False, err=err, job_id=job_id)
                self._handle_key_error(spec, key_id, err, job_id)
                raise
            except Exception as err:                      # a bug inside a provider must not kill the job
                wrapped = ProviderUnavailable(f"{type(err).__name__}: {err}")
                self._record(spec, key_id, op, t0, ok=False, err=wrapped, job_id=job_id)
                self._provider_failed(spec, wrapped, job_id)
                raise wrapped from err
            latency = (self._now() - t0) * 1000
            self._record(spec, key_id, op, t0, ok=True, tokens=(result.tokens_in, result.tokens_out),
                         meta=result.meta, job_id=job_id)
            self._succeeded(spec, key_id, job_id)
            return CallResult(result.data, spec.name, key_id or spec.name, latency, result.tokens_in, result.tokens_out)
        raise last

    # ------------------------------------------------------------ state updates
    def _record(self, spec, key_id, op, t0, ok, err=None, tokens=(0, 0), meta=None, job_id=None):
        now = self._now()
        latency = max((now - t0) * 1000, 0.0)
        self.store.log_usage(ts=now, pool=spec.pool, provider=spec.name, key_id=key_id or spec.name, op=op,
                             ok=int(ok), latency_ms=latency, tokens_in=tokens[0], tokens_out=tokens[1],
                             error_class=None if ok else type(err).__name__, job_id=job_id)
        ps = self.store.provider_state(spec.name)
        ew = latency if ps["ewma_latency_ms"] is None else 0.8 * ps["ewma_latency_ms"] + 0.2 * latency
        self.store.upsert("provider_state", "provider", spec.name, ewma_latency_ms=ew)
        self.store.bump("provider_state", "provider", spec.name, total_calls=1, total_errors=0 if ok else 1)
        if key_id:
            ks = self.store.key_state(key_id)
            kew = latency if (ks is None or ks["ewma_latency_ms"] is None) else 0.8 * ks["ewma_latency_ms"] + 0.2 * latency
            fields = {"last_used": now, "ewma_latency_ms": kew}
            if meta and meta.get("remaining") is not None:
                fields["reported_remaining"] = str(meta["remaining"])
            if not ok:
                fields["last_error"] = redact(f"{type(err).__name__}: {err}")[:200]
            self.store.upsert("key_state", "key_id", key_id, **fields)
            self.store.bump("key_state", "key_id", key_id, total_calls=1, total_errors=0 if ok else 1,
                            tokens_in=tokens[0], tokens_out=tokens[1])

    def _succeeded(self, spec, key_id, job_id):
        ps = self.store.provider_state(spec.name)
        if ps["status"] != "closed":
            self.store.log_event("provider_restored", f"{spec.name} is healthy again", pool=spec.pool,
                                 provider=spec.name, job_id=job_id)
        self.store.upsert("provider_state", "provider", spec.name, status="closed", consecutive_failures=0,
                          opened_count=0, last_success=self._now(), open_until=0)
        if key_id:
            ks = self.store.key_state(key_id)
            if ks and ks["status"] != "active":
                self.store.log_event("key_restored", f"key {ks['masked']} usable again", pool=spec.pool,
                                     provider=spec.name, key_id=key_id, job_id=job_id)
            self.store.upsert("key_state", "key_id", key_id, status="active", consecutive_failures=0,
                              cooldown_until=0, rate_limit_hits=0)

    def _provider_failed(self, spec, err, job_id=None, force_open=False):
        now, s = self._now(), self.settings
        ps = self.store.provider_state(spec.name)
        failures = ps["consecutive_failures"] + 1
        fields = {"consecutive_failures": failures, "last_failure": now, "last_error": redact(str(err))[:200]}
        if force_open or failures >= s["failure_threshold"]:
            cooldown = min(s["circuit_base_cooldown"] * (2 ** ps["opened_count"]), s["circuit_max_cooldown"])
            fields.update(status="open", open_until=now + cooldown, opened_count=ps["opened_count"] + 1)
            self.store.log_event("circuit_open", f"{spec.name} paused {cooldown:.0f}s: {type(err).__name__}",
                                 level="error", pool=spec.pool, provider=spec.name, job_id=job_id)
        self.store.upsert("provider_state", "provider", spec.name, **fields)

    def _handle_key_error(self, spec, key_id, err, job_id):
        now, s = self._now(), self.settings
        if key_id is None:                                  # keyless provider (local / Ollama)
            if not isinstance(err, BadRequest):
                self._provider_failed(spec, err, job_id)
            return
        if isinstance(err, AuthError):
            self.store.upsert("key_state", "key_id", key_id, status="invalid",
                              cooldown_until=now + s["invalid_recheck_seconds"])
            self.store.log_event("key_invalid", f"{err}", level="error", pool=spec.pool, provider=spec.name,
                                 key_id=key_id, job_id=job_id)
        elif isinstance(err, QuotaExhausted):
            until = now + err.retry_after if err.retry_after else min(now + s["quota_retry_seconds"],
                                                                      self._next_day(now))
            self.store.upsert("key_state", "key_id", key_id, status="exhausted", cooldown_until=until)
            self.store.log_event("quota_exhausted", f"parked {max(until - now, 0):.0f}s", level="warn",
                                 pool=spec.pool, provider=spec.name, key_id=key_id, job_id=job_id)
        elif isinstance(err, RateLimited):
            ks = self.store.key_state(key_id)
            hits = (ks["rate_limit_hits"] if ks else 0) + 1
            wait = err.retry_after or min(s["rate_limit_cooldown"] * (2 ** (hits - 1)), 300)
            self.store.upsert("key_state", "key_id", key_id, status="rate_limited", cooldown_until=now + wait,
                              rate_limit_hits=hits)
            self.store.log_event("rate_limited", f"cooldown {wait:.0f}s", level="warn", pool=spec.pool,
                                 provider=spec.name, key_id=key_id, job_id=job_id)
        # one line in history whenever a request rotates to another key of the same provider
        if len(self._keys_of(spec.name)) > 1:
            self.store.log_event("key_rotation", f"{type(err).__name__} -> trying next key", pool=spec.pool,
                                 provider=spec.name, key_id=key_id, job_id=job_id)

    # ------------------------------------------------------------ validation & recovery
    def _check(self, spec, key_id):
        provider, secret = self.providers[spec.name], self._secrets.get(key_id)
        provider.health_check(secret, min(spec.timeout, 15))

    def validate_all(self, pools=None):
        """Check every provider and every key. Returns {provider: {"ok":bool, "keys":{key_id: status}}}."""
        report = {}
        for spec in self.specs.values():
            if (pools and spec.pool not in pools) or not spec.enabled:
                continue
            entry = report[spec.name] = {"pool": spec.pool, "ok": False, "keys": {}}
            if not self.providers[spec.name].requires_key:
                ok = self._probe(spec, None)
                entry["ok"] = ok
                continue
            for kid in self._keys_of(spec.name):
                ok = self._probe(spec, kid)
                ks = self.store.key_state(kid)
                entry["keys"][kid] = "valid" if ok else (ks["status"] if ks else "unknown")
                entry["ok"] = entry["ok"] or ok
            if not entry["keys"]:
                self.store.log_event("validation", f"{spec.name}: no API keys configured", level="warn",
                                     pool=spec.pool, provider=spec.name)
        return report

    def _probe(self, spec, key_id):
        """Health check one provider/key and update state. True when healthy."""
        now = self._now()
        try:
            self._check(spec, key_id)
        except ApiError as err:
            if key_id and isinstance(err, (AuthError, QuotaExhausted, RateLimited)):
                self._handle_key_error(spec, key_id, err, None)
            else:
                self._provider_failed(spec, err, force_open=True)        # a failed health check = known down
                if key_id:
                    self.store.upsert("key_state", "key_id", key_id, last_error=redact(str(err))[:200])
            return False
        except Exception as err:
            self._provider_failed(spec, ProviderUnavailable(str(err)), force_open=True)
            return False
        self._succeeded(spec, key_id, None)
        if key_id:
            self.store.upsert("key_state", "key_id", key_id, last_validated=now)
        return True

    def probe_due(self):
        """Restore step. Probe open circuits and parked keys whose cool-down has passed."""
        now, restored = self._now(), []
        for spec in self.specs.values():
            if not spec.enabled:
                continue
            ps = self.store.provider_state(spec.name)
            if ps["admin_disabled"]:
                continue
            requires_key = self.providers[spec.name].requires_key
            if ps["status"] == "open" and now >= ps["open_until"]:
                keys = self._keys_of(spec.name) if requires_key else [None]
                keys = [k for k in keys if k is None or ((ks := self.store.key_state(k)) is not None and ks["status"] == "active")]
                if keys and self._probe(spec, keys[0]):
                    restored.append(spec.name)
                elif keys:
                    ps = self.store.provider_state(spec.name)       # failed probe: reopen, longer
                    cd = min(self.settings["circuit_base_cooldown"] * (2 ** ps["opened_count"]),
                             self.settings["circuit_max_cooldown"])
                    self.store.upsert("provider_state", "provider", spec.name, status="open",
                                      open_until=now + cd, opened_count=ps["opened_count"] + 1)
            if requires_key:
                for kid in self._keys_of(spec.name):
                    ks = self.store.key_state(kid)
                    if ks and ks["status"] != "active" and not ks["admin_disabled"] and now >= ks["cooldown_until"]:
                        if self._probe(spec, kid):
                            restored.append(kid)
        return restored

    def start_monitor(self, interval=None):
        """Background thread: periodic recovery probes."""
        if self._monitor and self._monitor.is_alive():
            return
        interval = interval or self.settings["monitor_interval"]
        self._stop.clear()

        def loop():
            while not self._stop.wait(interval):
                try:
                    self.probe_due()
                except Exception as err:        # the monitor must never die
                    self.store.log_event("monitor_error", str(err), level="error")
        self._monitor = threading.Thread(target=loop, name="api-monitor", daemon=True)
        self._monitor.start()

    def stop_monitor(self):
        self._stop.set()

    # ------------------------------------------------------------ admin actions
    def set_provider_enabled(self, name, enabled):
        self.store.upsert("provider_state", "provider", name, admin_disabled=0 if enabled else 1)
        self.store.log_event("admin", f"{name} {'enabled' if enabled else 'disabled'}", provider=name)

    def set_key_enabled(self, key_id, enabled):
        self.store.upsert("key_state", "key_id", key_id, admin_disabled=0 if enabled else 1)
        self.store.log_event("admin", f"key {'enabled' if enabled else 'disabled'}", key_id=key_id)

    def reset_provider(self, name):
        self.store.upsert("provider_state", "provider", name, status="closed", open_until=0,
                          consecutive_failures=0, opened_count=0)
        for kid in self._keys_of(name):
            self.store.upsert("key_state", "key_id", kid, status="active", cooldown_until=0, rate_limit_hits=0)
        self.store.log_event("admin", f"{name} reset", provider=name)

    # ------------------------------------------------------------ read model for the dashboard
    def snapshot(self):
        now, pools = self._now(), {p: [] for p in POOLS}
        for spec in sorted(self.specs.values(), key=lambda s: (s.pool, s.priority)):
            ps = self.store.provider_state(spec.name)
            keys = []
            for kid in self._keys_of(spec.name):
                ks = self.store.key_state(kid)
                if ks is None:
                    continue
                day = self._day_start(now)
                keys.append({**{k: ks[k] for k in ("key_id", "masked", "fingerprint", "label", "source", "status",
                                                    "admin_disabled", "total_calls", "total_errors", "tokens_in",
                                                    "tokens_out", "ewma_latency_ms", "last_error", "last_used",
                                                    "reported_remaining", "cooldown_until")},
                             "calls_today": self.store.count_calls(kid, day),
                             "tokens_today": self.store.sum_tokens(kid, day),
                             "daily_limit": spec.limits.get("rpd"), "rpm_limit": spec.limits.get("rpm"),
                             "available": self._key_wait(spec, ks, now) is None})
            status = "disabled" if (ps["admin_disabled"] or not spec.enabled) else \
                     ("open" if ps["status"] == "open" and now < ps["open_until"] else
                      ("half_open" if ps["status"] == "open" else "healthy"))
            if status == "healthy" and self.providers[spec.name].requires_key and not any(k["available"] for k in keys):
                status = "no_usable_key"
            pools[spec.pool].append({"name": spec.name, "type": spec.type, "priority": spec.priority,
                                     "status": status, "open_until": ps["open_until"],
                                     "failures": ps["consecutive_failures"], "latency_ms": ps["ewma_latency_ms"],
                                     "calls": ps["total_calls"], "errors": ps["total_errors"],
                                     "last_error": ps["last_error"], "needs_key": self.providers[spec.name].requires_key,
                                     "keys": keys})
        return pools

    def pool_available(self, pool):
        cands, _ = self._candidates(pool)
        return bool(cands)
