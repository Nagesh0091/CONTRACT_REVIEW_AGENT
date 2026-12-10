"""Admin dashboard: providers, keys, usage, failures, failover history and jobs.

    export API_MANAGER_ADMIN_PASSWORD='choose-a-long-password'
    streamlit run app/admin_dashboard.py --server.address 127.0.0.1

Keys are never displayed: only a fingerprint and the last 4 characters. Bind it to localhost or put
it behind your VPN / reverse proxy with TLS; do not expose it to the internet.
"""
import hmac
import os
import sys
import time
from datetime import datetime
from pathlib import Path

import pandas as pd
import streamlit as st

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from G_api_and_model_routing.G1_api_manager import ApiManager, KeyVault, StateStore, resolve_master_key   # noqa: E402
from G_api_and_model_routing.G1_api_manager.G1f_keystore import VaultError                                       # noqa: E402

CONFIG = os.environ.get("API_MANAGER_CONFIG", str(ROOT / "config" / "providers.json"))
DB = os.environ.get("API_MANAGER_DB", str(ROOT / "data" / "state" / "api_manager.db"))
ICON = {"healthy": "🟢", "open": "🔴", "half_open": "🟡", "no_usable_key": "🟠", "disabled": "⚫"}
KEY_ICON = {"active": "🟢", "invalid": "🔴", "exhausted": "🟠", "rate_limited": "🟡"}

st.set_page_config(page_title="API Manager", layout="wide")


def gate():
    expected = os.environ.get("API_MANAGER_ADMIN_PASSWORD", "")
    if not expected:
        st.error("Set the API_MANAGER_ADMIN_PASSWORD environment variable to use this dashboard.")
        st.stop()
    if st.session_state.get("ok"):
        return
    pw = st.text_input("Admin password", type="password")
    if pw:
        if hmac.compare_digest(pw.encode(), expected.encode()):
            st.session_state["ok"] = True
            st.rerun()
        time.sleep(1)                                   # slow down guessing
        st.error("Wrong password.")
    st.stop()


@st.cache_resource
def get_manager():
    store = StateStore(DB)
    try:
        vault = KeyVault(store, resolve_master_key())
    except VaultError:
        vault = None
    from G_api_and_model_routing.G1_api_manager.G1b_config import load_config
    return ApiManager(load_config(CONFIG), store, vault)


def ts(v):
    return datetime.fromtimestamp(v).strftime("%Y-%m-%d %H:%M:%S") if v else "-"


def main():
    gate()
    mgr = get_manager()
    st.title("API Manager")
    top = st.columns([1, 1, 1, 4])
    if top[0].button("🔄 Refresh"):
        st.rerun()
    if top[1].button("✅ Validate all"):
        with st.spinner("Checking every provider and key..."):
            mgr.validate_all()
    if top[2].button("♻️ Probe recovery"):
        mgr.probe_due()
    snap = mgr.snapshot()

    tab_over, tab_keys, tab_usage, tab_hist, tab_jobs, tab_admin = st.tabs(
        ["Overview", "Providers & keys", "Usage", "Failover history", "Jobs", "Admin"])

    with tab_over:
        for pool, provs in snap.items():
            available = any(p["status"] == "healthy" for p in provs)
            st.subheader(f"{'🟢' if available else '🔴'} {pool.upper()} pool")
            if not provs:
                st.caption("No providers configured.")
                continue
            st.dataframe(pd.DataFrame([{
                "": ICON.get(p["status"], "?"), "provider": p["name"], "type": p["type"], "priority": p["priority"],
                "status": p["status"], "keys": f"{sum(k['available'] for k in p['keys'])}/{len(p['keys'])} usable"
                if p["needs_key"] else "no key needed", "latency ms": round(p["latency_ms"] or 0),
                "calls": p["calls"], "errors": p["errors"], "paused until": ts(p["open_until"]) if p["status"] == "open" else "-",
                "last error": p["last_error"] or ""} for p in provs]), hide_index=True, use_container_width=True)

    with tab_keys:
        rows = [{"": KEY_ICON.get(k["status"], "?"), "provider": p["name"], "key": f"{k['fingerprint']} ({k['masked']})",
                 "label": k["label"], "source": k["source"], "status": "disabled" if k["admin_disabled"] else k["status"],
                 "calls today": k["calls_today"], "daily limit": k["daily_limit"], "tokens today": k["tokens_today"],
                 "reported remaining": k["reported_remaining"], "total calls": k["total_calls"], "errors": k["total_errors"],
                 "avg latency ms": round(k["ewma_latency_ms"] or 0), "retry after": ts(k["cooldown_until"]) if k["status"] != "active" else "-",
                 "last error": k["last_error"] or ""} for provs in snap.values() for p in provs for k in p["keys"]]
        st.dataframe(pd.DataFrame(rows), hide_index=True, use_container_width=True) if rows else st.info("No keys loaded yet.")

    with tab_usage:
        hours = st.slider("Hours to show", 1, 168, 24)
        since = time.time() - hours * 3600
        usage = pd.DataFrame(mgr.store.query("SELECT * FROM usage WHERE ts>=?", (since,)))
        if usage.empty:
            st.info("No calls recorded in this period.")
        else:
            usage["time"] = pd.to_datetime(usage["ts"], unit="s").dt.floor("h")
            c1, c2 = st.columns(2)
            c1.caption("Calls per hour by provider")
            c1.bar_chart(usage.pivot_table(index="time", columns="provider", values="id", aggfunc="count").fillna(0))
            c2.caption("Average latency (ms) by provider")
            c2.bar_chart(usage.groupby("provider")["latency_ms"].mean())
            c3, c4 = st.columns(2)
            c3.caption("Failures by error class")
            fails = usage[usage["ok"] == 0]
            c3.bar_chart(fails.groupby("error_class")["id"].count()) if not fails.empty else c3.write("No failures 🎉")
            c4.caption("Tokens by provider")
            c4.bar_chart(usage.groupby("provider")[["tokens_in", "tokens_out"]].sum())

    with tab_hist:
        kinds = ["failover", "key_rotation", "circuit_open", "provider_restored", "key_restored", "key_invalid",
                 "quota_exhausted", "rate_limited", "retry", "no_provider", "job_paused", "admin", "validation"]
        pick = st.multiselect("Event types", kinds, default=kinds[:8])
        ev = pd.DataFrame(mgr.store.events(500, pick or None))
        if ev.empty:
            st.info("No events yet.")
        else:
            ev["time"] = ev["ts"].map(ts)
            st.dataframe(ev[["time", "level", "type", "pool", "provider", "key_id", "detail", "job_id"]],
                         hide_index=True, use_container_width=True)

    with tab_jobs:
        jobs = pd.DataFrame(mgr.store.query("SELECT job_id,status,current_stage,error,updated,retry_after FROM jobs ORDER BY updated DESC LIMIT 100"))
        if jobs.empty:
            st.info("No jobs yet.")
        else:
            jobs["updated"] = jobs["updated"].map(ts)
            jobs["retry_after"] = jobs["retry_after"].map(ts)
            st.dataframe(jobs, hide_index=True, use_container_width=True)
            job_id = st.selectbox("Stage details", jobs["job_id"])
            st.dataframe(pd.DataFrame(mgr.store.query(
                "SELECT stage,status,attempts,error FROM job_stages WHERE job_id=?", (job_id,))), hide_index=True)

    with tab_admin:
        names = [p["name"] for provs in snap.values() for p in provs]
        c1, c2 = st.columns(2)
        with c1:
            st.subheader("Provider controls")
            name = st.selectbox("Provider", names) if names else None
            if name:
                b = st.columns(3)
                if b[0].button("Disable"):
                    mgr.set_provider_enabled(name, False); st.rerun()
                if b[1].button("Enable"):
                    mgr.set_provider_enabled(name, True); st.rerun()
                if b[2].button("Reset circuit"):
                    mgr.reset_provider(name); st.rerun()
            all_keys = {f"{p['name']} · {k['fingerprint']}": k["key_id"]
                        for provs in snap.values() for p in provs for k in p["keys"]}
            if all_keys:
                st.subheader("Key controls")
                label = st.selectbox("Key", list(all_keys))
                b = st.columns(3)
                if b[0].button("Disable key") and label is not None:
                    mgr.set_key_enabled(all_keys[label], False); st.rerun()
                if b[1].button("Enable key") and label is not None:
                    mgr.set_key_enabled(all_keys[label], True); st.rerun()
                if b[2].button("Remove key") and label is not None and mgr.vault:
                    mgr.vault.remove(all_keys[label]); mgr.reload_keys(); st.rerun()
        with c2:
            st.subheader("Add an API key")
            if not mgr.vault:
                st.warning("No master key. Run `python scripts/manage_keys.py init` first.")
            else:
                with st.form("addkey", clear_on_submit=True):
                    prov = st.selectbox("Provider", names)
                    secret = st.text_input("API key", type="password")
                    note = st.text_input("Label (optional)")
                    if st.form_submit_button("Save encrypted") and secret:
                        mgr.vault.add(prov, secret, note)
                        mgr.reload_keys()
                        st.success("Saved. The key is encrypted and will not be shown again.")


main()
