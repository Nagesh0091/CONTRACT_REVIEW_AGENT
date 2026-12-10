"""Encrypted API key vault.

Keys can come from two places, and neither is ever written in plain text:
  1. environment variables named in config/providers.json  (e.g. GROQ_API_KEYS=k1,k2)
  2. this vault: encrypted with Fernet (AES-128-CBC + HMAC) inside the SQLite database.
     Add keys with `python scripts/manage_keys.py add ...` or the admin dashboard.

The master key that unlocks the vault comes from API_MANAGER_MASTER_KEY, or from a
0600 file `.secrets/master.key` that `manage_keys.py init` creates. Keep it out of git.
"""
import os
import time
from pathlib import Path

from .G1e_redaction import fingerprint, mask, register_secret

MASTER_ENV = "API_MANAGER_MASTER_KEY"
DEFAULT_MASTER_FILE = Path(".secrets/master.key")


class VaultError(RuntimeError):
    pass


def _fernet_cls():
    try:
        from cryptography.fernet import Fernet
    except ImportError as err:
        raise VaultError("Install the 'cryptography' package to use the encrypted key vault.") from err
    return Fernet


def generate_master_key():
    return _fernet_cls().generate_key().decode()


def resolve_master_key(master_file=DEFAULT_MASTER_FILE, create=False):
    env = os.environ.get(MASTER_ENV)
    if env:
        return env.encode()
    master_file = Path(master_file)
    if master_file.exists():
        return master_file.read_bytes().strip()
    if not create:
        raise VaultError(f"No master key. Set {MASTER_ENV} or run: python scripts/manage_keys.py init")
    master_file.parent.mkdir(parents=True, exist_ok=True)
    master_file.write_text(generate_master_key())
    try:
        os.chmod(master_file, 0o600)
    except OSError:
        pass
    return master_file.read_bytes().strip()


class KeyVault:
    def __init__(self, store, master_key):
        self.store = store
        self.fernet = _fernet_cls()(master_key)

    def add(self, provider, secret, label=""):
        secret = secret.strip()
        if len(secret) < 8:
            raise VaultError("That does not look like an API key.")
        fp = fingerprint(secret)
        key_id = f"{provider}:{fp}"
        self.store.upsert("vault", "key_id", key_id, provider=provider, label=label, fingerprint=fp,
                          ciphertext=self.fernet.encrypt(secret.encode()), created=time.time())
        register_secret(secret)
        return key_id

    def remove(self, key_id):
        self.store.execute("DELETE FROM vault WHERE key_id=?", (key_id,))
        self.store.execute("DELETE FROM key_state WHERE key_id=?", (key_id,))

    def list(self):
        """Metadata only. Never returns a secret."""
        return self.store.query("SELECT key_id, provider, label, fingerprint, created FROM vault ORDER BY created")

    def load_all(self):
        """{key_id: (provider, label, secret)} for the backend's memory only."""
        out = {}
        for row in self.store.query("SELECT * FROM vault"):
            try:
                secret = self.fernet.decrypt(bytes(row["ciphertext"])).decode()
            except Exception as err:
                raise VaultError("Vault cannot be decrypted. Wrong master key?") from err
            register_secret(secret)
            out[row["key_id"]] = (row["provider"], row["label"], secret)
        return out


def keys_from_env(env_names):
    """Read comma-separated keys from one or more environment variables."""
    found = []
    for name in env_names:
        for part in os.environ.get(name, "").split(","):
            part = part.strip()
            if part:
                register_secret(part)
                found.append(part)
    return found


def describe(secret):
    return {"fingerprint": fingerprint(secret), "masked": mask(secret)}
