"""Failover, rotation, retry/backoff, recovery, quotas, key vault and redaction."""
import pytest

import M01_fakes as fakes
from G_api_and_model_routing.G1_api_manager import (AuthError, BadRequest, KeyVault, NoProviderAvailable, ProviderTimeout,
                           ProviderUnavailable, QuotaExhausted, RateLimited, StateStore, generate_master_key)
from M01_fakes import CALLS, SCRIPT, make_manager

K = ["sk-aaaaaaaa1111", "sk-bbbbbbbb2222"]
MSG = {"messages": [{"role": "user", "content": "hi"}]}


def events(mgr, type_):
    return [e for e in mgr.store.events(500) if e["type"] == type_]


def test_rotates_key_on_auth_error(monkeypatch):
    mgr, _ = make_manager([("llm", "A", 1, K, {})], monkeypatch)
    SCRIPT[("A", K[0])] = [AuthError("bad key")]
    SCRIPT[("A", K[1])] = [AuthError("bad key")]
    # whichever key is tried first fails; the other must be tried next, then both parked as invalid
    with pytest.raises(NoProviderAvailable):
        mgr.call("llm", "chat", MSG)
    assert all((ks := mgr.store.key_state(k)) is not None and ks["status"] == "invalid" for k in mgr._secrets)
    assert len(events(mgr, "key_invalid")) == 2


def test_one_bad_key_one_good_key_succeeds(monkeypatch):
    mgr, _ = make_manager([("llm", "A", 1, K, {})], monkeypatch)
    bad = fingerprint_key(mgr, K[0])
    SCRIPT[("A", K[0])] = [AuthError("revoked")] * 5
    for _ in range(4):
        res = mgr.call("llm", "chat", MSG)
        assert res.provider == "A"
    ks = mgr.store.key_state(bad)
    assert ks is not None and ks["status"] == "invalid"
    assert all(k != K[0] for _, k in CALLS[1:])          # never retried after invalid


def fingerprint_key(mgr, secret):
    from G_api_and_model_routing.G1_api_manager.G1e_redaction import fingerprint
    return f"{[n for n in mgr.specs][0]}:{fingerprint(secret)}"


def test_quota_exhausted_parks_key_until_reset(monkeypatch):
    mgr, clock = make_manager([("llm", "A", 1, K[:1], {})], monkeypatch, {"quota_retry_seconds": 600})
    SCRIPT[("A", K[0])] = [QuotaExhausted("no credit")]
    with pytest.raises(NoProviderAvailable) as e:
        mgr.call("llm", "chat", MSG)
    assert e.value.retry_after and e.value.retry_after <= 600
    n = len(CALLS)
    with pytest.raises(NoProviderAvailable):
        mgr.call("llm", "chat", MSG)
    assert len(CALLS) == n                                   # parked key not touched again
    clock.advance(601)
    assert mgr.call("llm", "chat", MSG).provider == "A"      # restored automatically
    assert events(mgr, "key_restored")


def test_rate_limit_honours_retry_after_and_fails_over(monkeypatch):
    mgr, clock = make_manager([("llm", "A", 1, K[:1], {}), ("llm", "B", 2, K[1:], {})], monkeypatch)
    SCRIPT[("A", K[0])] = [RateLimited("slow down", retry_after=45)]
    assert mgr.call("llm", "chat", MSG).provider == "B"
    assert mgr.call("llm", "chat", MSG).provider == "B"      # A still cooling down
    clock.advance(46)
    assert mgr.call("llm", "chat", MSG).provider == "A"


def test_timeout_retries_with_backoff_then_fails_over(monkeypatch):
    mgr, clock = make_manager([("llm", "A", 1, K[:1], {}), ("llm", "B", 2, K[1:], {})], monkeypatch)
    SCRIPT[("A", K[0])] = [ProviderTimeout("t")] * 3
    res = mgr.call("llm", "chat", MSG)
    assert res.provider == "B" and res.failovers >= 1
    assert [c for c in CALLS].count(("A", K[0])) == 3        # 1 try + 2 retries
    assert len(clock.slept) == 2 and clock.slept[1] > clock.slept[0] * 1.2   # exponential growth
    assert events(mgr, "failover") and events(mgr, "retry")


def test_circuit_opens_then_provider_is_restored(monkeypatch):
    mgr, clock = make_manager([("llm", "A", 1, K[:1], {}), ("llm", "B", 2, K[1:], {})], monkeypatch,
                              {"failure_threshold": 2, "circuit_base_cooldown": 30})
    SCRIPT[("A", K[0])] = [ProviderUnavailable("503")] * 6      # two full retry sequences
    mgr.call("llm", "chat", MSG)
    mgr.call("llm", "chat", MSG)
    assert mgr.snapshot()["llm"][0]["status"] == "open"
    CALLS.clear()
    mgr.call("llm", "chat", MSG)
    assert all(name == "B" for name, _ in CALLS)               # A skipped while open
    clock.advance(31)
    assert mgr.probe_due() == ["A"]                            # health probe succeeds (script exhausted)
    assert mgr.snapshot()["llm"][0]["status"] == "healthy"
    assert mgr.call("llm", "chat", MSG).provider == "A"
    assert events(mgr, "circuit_open") and events(mgr, "provider_restored")


def test_failed_probe_reopens_with_longer_cooldown(monkeypatch):
    mgr, clock = make_manager([("llm", "A", 1, K[:1], {})], monkeypatch, {"failure_threshold": 1, "circuit_base_cooldown": 10})
    SCRIPT[("A", K[0])] = [ProviderUnavailable("x")] * 6
    with pytest.raises(NoProviderAvailable):
        mgr.call("llm", "chat", MSG)
    first = mgr.store.provider_state("A")["open_until"] - clock()
    clock.advance(first + 1)
    assert mgr.probe_due() == []
    second = mgr.store.provider_state("A")["open_until"] - clock()
    assert second > first


def test_no_provider_raises_with_retry_hint(monkeypatch):
    mgr, _ = make_manager([("llm", "A", 1, K[:1], {})], monkeypatch)
    SCRIPT[("A", K[0])] = [RateLimited("x", retry_after=20)]
    with pytest.raises(NoProviderAvailable) as e:
        mgr.call("llm", "chat", MSG)
    assert e.value.pool == "llm" and e.value.retry_after


def test_pools_are_independent(monkeypatch):
    mgr, _ = make_manager([("llm", "A", 1, K[:1], {}), ("embeddings", "E", 1, K[1:], {})], monkeypatch)
    SCRIPT[("A", K[0])] = [AuthError("x")]
    with pytest.raises(NoProviderAvailable):
        mgr.call("llm", "chat", MSG)
    assert mgr.call("embeddings", "embed", {"texts": ["a b"]}).provider == "E"
    assert not mgr.pool_available("llm") and mgr.pool_available("embeddings")


def test_bad_request_does_not_blame_key(monkeypatch):
    mgr, _ = make_manager([("llm", "A", 1, K[:1], {}), ("llm", "B", 2, K[1:], {})], monkeypatch)
    SCRIPT[("A", K[0])] = [BadRequest("too long")]
    assert mgr.call("llm", "chat", MSG).provider == "B"
    ks = mgr.store.key_state(fingerprint_key(mgr, K[0]))
    assert ks is not None and ks["status"] == "active"
    SCRIPT[("A", K[0])] = [BadRequest("bad")]
    SCRIPT[("B", K[1])] = [BadRequest("bad")]
    with pytest.raises(BadRequest):
        mgr.call("llm", "chat", MSG)


def test_keyless_provider_is_last_resort_fallback(monkeypatch):
    mgr, _ = make_manager([("llm", "cloud", 1, K[:1], {}), ("llm", "local", 9, [], {"options": {"needs_key": False}})],
                          monkeypatch)
    SCRIPT[("cloud", K[0])] = [AuthError("x")]
    assert mgr.call("llm", "chat", MSG).provider == "local"


def test_local_rpm_limit_spills_to_next_provider(monkeypatch):
    mgr, _ = make_manager([("llm", "A", 1, K[:1], {"limits": {"rpm": 2}}), ("llm", "B", 2, K[1:], {})], monkeypatch)
    assert [mgr.call("llm", "chat", MSG).provider for _ in range(4)] == ["A", "A", "B", "B"]


def test_round_robin_between_keys(monkeypatch):
    mgr, clock = make_manager([("llm", "A", 1, K, {})], monkeypatch)
    used = []
    for _ in range(4):
        used.append(mgr.call("llm", "chat", MSG).key_id)
        clock.advance(1)
    assert len(set(used)) == 2 and used[0] != used[1]


def test_validate_all_flags_bad_keys(monkeypatch):
    mgr, _ = make_manager([("llm", "A", 1, K, {}), ("ocr", "O", 1, [], {})], monkeypatch)
    SCRIPT[("A", K[0])] = [AuthError("x")]
    SCRIPT[("A", K[1])] = ["ok"]
    report = mgr.validate_all()
    statuses = sorted(report["A"]["keys"].values())
    assert statuses == ["invalid", "valid"]
    assert report["A"]["ok"] is True
    assert report["O"]["ok"] is False and events(mgr, "validation")      # no keys configured


def test_usage_and_tokens_are_tracked(monkeypatch):
    mgr, _ = make_manager([("llm", "A", 1, K[:1], {})], monkeypatch)
    mgr.call("llm", "chat", MSG)
    mgr.call("llm", "chat", MSG)
    key = mgr.snapshot()["llm"][0]["keys"][0]
    assert key["total_calls"] == 2 and key["tokens_in"] == 10 and key["tokens_out"] == 14
    assert key["calls_today"] == 2 and "sk-" not in str(mgr.snapshot())


def test_admin_disable_and_reset(monkeypatch):
    mgr, _ = make_manager([("llm", "A", 1, K[:1], {}), ("llm", "B", 2, K[1:], {})], monkeypatch)
    mgr.set_provider_enabled("A", False)
    assert mgr.call("llm", "chat", MSG).provider == "B"
    mgr.set_provider_enabled("A", True)
    assert mgr.call("llm", "chat", MSG).provider == "A"


# ----------------------------------------------------------------- vault & redaction
def test_vault_encrypts_and_never_lists_secrets(tmp_path):
    store = StateStore(tmp_path / "s.db")
    vault = KeyVault(store, generate_master_key())
    secret = "sk-supersecret-1234567890"
    key_id = vault.add("A", secret, "prod")
    assert secret not in str(vault.list())
    assert secret.encode() not in (tmp_path / "s.db").read_bytes()
    assert vault.load_all()[key_id][2] == secret
    with pytest.raises(Exception):
        KeyVault(store, generate_master_key()).load_all()          # wrong master key


def test_vault_keys_reach_the_manager(tmp_path, monkeypatch):
    store = StateStore(tmp_path / "s.db")
    vault = KeyVault(store, generate_master_key())
    vault.add("A", "sk-vaultkey-abcdefgh")
    SCRIPT.clear()
    from G_api_and_model_routing.G1_api_manager import ApiManager
    mgr = ApiManager.from_dict({"pools": {"llm": [{"name": "A", "type": "fake"}]}}, store=store, vault=vault)
    assert mgr.call("llm", "chat", MSG).provider == "A"
    assert mgr.snapshot()["llm"][0]["keys"][0]["source"] == "vault"


def test_secrets_never_reach_events(monkeypatch):
    mgr, _ = make_manager([("llm", "A", 1, K[:1], {})], monkeypatch)
    SCRIPT[("A", K[0])] = [AuthError(f"invalid key {K[0]} rejected")]
    with pytest.raises(NoProviderAvailable):
        mgr.call("llm", "chat", MSG)
    blob = str(mgr.store.events(100)) + str(mgr.store.query("SELECT * FROM key_state"))
    assert K[0] not in blob


def test_unknown_type_and_pool_mismatch_rejected():
    from G_api_and_model_routing.G1_api_manager import ApiManager
    with pytest.raises(ValueError):
        ApiManager.from_dict({"pools": {"llm": [{"name": "X", "type": "nope"}]}}, store=StateStore(":memory:"))
    with pytest.raises(ValueError):
        ApiManager.from_dict({"pools": {"llm": [{"name": "X", "type": "tesseract_local"}]}}, store=StateStore(":memory:"))


def test_failed_health_check_opens_circuit_immediately(monkeypatch):
    mgr, clock = make_manager([("llm", "A", 1, K[:1], {}), ("llm", "local", 9, [], {"options": {"needs_key": False}})],
                              monkeypatch, {"failure_threshold": 5})
    SCRIPT[("local", None)] = [ProviderUnavailable("connection refused")]
    mgr.validate_all()
    assert [p["status"] for p in mgr.snapshot()["llm"]] == ["healthy", "open"]
    assert mgr.call("llm", "chat", MSG).provider == "A"
