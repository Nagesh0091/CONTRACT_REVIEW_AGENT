"""Check every provider and key right now (what the backend also does at start-up).
    python scripts/check_providers.py"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from G_api_and_model_routing.G1_api_manager import ApiManager   # noqa: E402

mgr = ApiManager.from_files(ROOT / "config" / "providers.json", ROOT / "data" / "state" / "api_manager.db")
report = mgr.validate_all()
for name, r in report.items():
    keys = ", ".join(f"{k.split(':')[1]}={v}" for k, v in r["keys"].items()) or ("no key needed" if r["ok"] else ("unreachable" if not mgr.providers[name].requires_key else "no keys configured"))
    print(f"{'OK  ' if r['ok'] else 'DOWN'} [{r['pool']:<10}] {name:<14} {keys}")
for pool, provs in mgr.snapshot().items():
    print(f"pool {pool:<10} usable: {'yes' if mgr.pool_available(pool) else 'NO'}")
sys.exit(0 if all(mgr.pool_available(p) for p in ("embeddings", "document")) else 1)
