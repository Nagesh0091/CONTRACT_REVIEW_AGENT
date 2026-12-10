"""Manage the encrypted key vault. Keys are typed at a hidden prompt (never in shell history).

    python scripts/manage_keys.py init                       # create the master key (.secrets/master.key)
    python scripts/manage_keys.py add groq                   # prompts for the key, stores it encrypted
    python scripts/manage_keys.py list                       # fingerprints only, never secrets
    python scripts/manage_keys.py remove groq:1a2b3c4d5e
Provider names are the "name" fields in config/providers.json.
"""
import argparse
import getpass
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from G_api_and_model_routing.G1_api_manager import KeyVault, StateStore, resolve_master_key   # noqa: E402

ap = argparse.ArgumentParser()
sub = ap.add_subparsers(dest="cmd", required=True)
sub.add_parser("init")
a = sub.add_parser("add"); a.add_argument("provider"); a.add_argument("--label", default="")
sub.add_parser("list")
r = sub.add_parser("remove"); r.add_argument("key_id")
args = ap.parse_args()

if args.cmd == "init":
    resolve_master_key(ROOT / ".secrets" / "master.key", create=True)
    print("Master key ready in .secrets/master.key (keep it private and back it up; without it stored keys are lost).")
    sys.exit(0)

vault = KeyVault(StateStore(ROOT / "data" / "state" / "api_manager.db"), resolve_master_key(ROOT / ".secrets" / "master.key"))
if args.cmd == "add":
    key_id = vault.add(args.provider, getpass.getpass(f"API key for {args.provider} (hidden): "), args.label)
    print("saved:", key_id)
elif args.cmd == "list":
    for row in vault.list():
        print(f"{row['key_id']:<28} {row['label'] or ''}")
elif args.cmd == "remove":
    vault.remove(args.key_id)
    print("removed:", args.key_id)
