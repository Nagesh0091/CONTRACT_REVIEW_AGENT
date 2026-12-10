"""SQLite state shared by the backend and the admin dashboard (separate processes).

Holds: provider/key health, usage log, failover events, encrypted key vault, jobs and
their stage checkpoints. Secrets are never stored here in plain text.
"""
import json
import sqlite3
import threading
import time
from pathlib import Path

SCHEMA = """
CREATE TABLE IF NOT EXISTS provider_state(
  provider TEXT PRIMARY KEY, status TEXT DEFAULT 'closed', open_until REAL DEFAULT 0,
  consecutive_failures INTEGER DEFAULT 0, opened_count INTEGER DEFAULT 0,
  admin_disabled INTEGER DEFAULT 0, last_error TEXT, last_success REAL, last_failure REAL,
  ewma_latency_ms REAL, total_calls INTEGER DEFAULT 0, total_errors INTEGER DEFAULT 0);
CREATE TABLE IF NOT EXISTS key_state(
  key_id TEXT PRIMARY KEY, provider TEXT, source TEXT, fingerprint TEXT, masked TEXT, label TEXT,
  status TEXT DEFAULT 'active', cooldown_until REAL DEFAULT 0, admin_disabled INTEGER DEFAULT 0,
  consecutive_failures INTEGER DEFAULT 0, rate_limit_hits INTEGER DEFAULT 0, last_error TEXT,
  last_used REAL DEFAULT 0, last_validated REAL, total_calls INTEGER DEFAULT 0,
  total_errors INTEGER DEFAULT 0, tokens_in INTEGER DEFAULT 0, tokens_out INTEGER DEFAULT 0,
  ewma_latency_ms REAL, reported_remaining TEXT);
CREATE TABLE IF NOT EXISTS usage(
  id INTEGER PRIMARY KEY AUTOINCREMENT, ts REAL, pool TEXT, provider TEXT, key_id TEXT, op TEXT,
  ok INTEGER, latency_ms REAL, tokens_in INTEGER, tokens_out INTEGER, error_class TEXT, job_id TEXT);
CREATE INDEX IF NOT EXISTS usage_key_ts ON usage(key_id, ts);
CREATE TABLE IF NOT EXISTS events(
  id INTEGER PRIMARY KEY AUTOINCREMENT, ts REAL, level TEXT, type TEXT, pool TEXT,
  provider TEXT, key_id TEXT, detail TEXT, job_id TEXT);
CREATE TABLE IF NOT EXISTS vault(
  key_id TEXT PRIMARY KEY, provider TEXT, label TEXT, fingerprint TEXT, ciphertext BLOB, created REAL);
CREATE TABLE IF NOT EXISTS jobs(
  job_id TEXT PRIMARY KEY, status TEXT, meta_json TEXT, created REAL, updated REAL,
  current_stage TEXT, error TEXT, retry_after REAL);
CREATE TABLE IF NOT EXISTS job_stages(
  job_id TEXT, stage TEXT, status TEXT, attempts INTEGER DEFAULT 0, output_json TEXT,
  error TEXT, started REAL, finished REAL, PRIMARY KEY(job_id, stage));
"""


class StateStore:
    def __init__(self, path="data/state/api_manager.db"):
        self.path = str(path)
        if self.path != ":memory:":
            Path(self.path).parent.mkdir(parents=True, exist_ok=True)
        self._lock = threading.RLock()
        self._mem = sqlite3.connect(":memory:", check_same_thread=False) if self.path == ":memory:" else None
        with self._lock:
            conn = self._conn()
            conn.executescript(SCHEMA)
            conn.commit()
            self._release(conn)

    # one short-lived connection per operation keeps two processes (backend, dashboard) safe
    def _conn(self):
        if self._mem is not None:
            self._mem.row_factory = sqlite3.Row
            return self._mem
        conn = sqlite3.connect(self.path, timeout=30)
        conn.row_factory = sqlite3.Row
        conn.execute("PRAGMA journal_mode=WAL")
        return conn

    def _release(self, conn):
        if conn is not self._mem:
            conn.close()

    def execute(self, sql, params=()):
        with self._lock:
            conn = self._conn()
            try:
                cur = conn.execute(sql, params)
                conn.commit()
                return cur.lastrowid
            finally:
                self._release(conn)

    def query(self, sql, params=()):
        with self._lock:
            conn = self._conn()
            try:
                return [dict(r) for r in conn.execute(sql, params).fetchall()]
            finally:
                self._release(conn)

    def one(self, sql, params=()):
        rows = self.query(sql, params)
        return rows[0] if rows else None

    # ----------------------------------------------------------- generic upsert
    def upsert(self, table, pk, pk_value, **fields):
        row = self.one(f"SELECT 1 FROM {table} WHERE {pk}=?", (pk_value,))
        if row is None:
            cols = [pk, *fields]
            self.execute(f"INSERT INTO {table}({','.join(cols)}) VALUES({','.join('?' * len(cols))})",
                         (pk_value, *fields.values()))
        elif fields:
            sets = ",".join(f"{c}=?" for c in fields)
            self.execute(f"UPDATE {table} SET {sets} WHERE {pk}=?", (*fields.values(), pk_value))

    def bump(self, table, pk, pk_value, **increments):
        sets = ",".join(f"{c}={c}+?" for c in increments)
        self.execute(f"UPDATE {table} SET {sets} WHERE {pk}=?", (*increments.values(), pk_value))

    # ----------------------------------------------------------- providers & keys
    def provider_state(self, name):
        self.upsert("provider_state", "provider", name)
        row = self.one("SELECT * FROM provider_state WHERE provider=?", (name,))
        assert row is not None
        return row

    def key_state(self, key_id):
        return self.one("SELECT * FROM key_state WHERE key_id=?", (key_id,))

    def keys_for(self, provider):
        return self.query("SELECT * FROM key_state WHERE provider=? ORDER BY last_used", (provider,))

    # ----------------------------------------------------------- usage & events
    def log_usage(self, **row):
        cols = ["ts", "pool", "provider", "key_id", "op", "ok", "latency_ms",
                "tokens_in", "tokens_out", "error_class", "job_id"]
        self.execute(f"INSERT INTO usage({','.join(cols)}) VALUES({','.join('?' * len(cols))})",
                     tuple(row.get(c) for c in cols))

    def count_calls(self, key_id, since):
        r = self.one("SELECT COUNT(*) n FROM usage WHERE key_id=? AND ts>=?", (key_id, since))
        return r["n"] if r else 0

    def sum_tokens(self, key_id, since):
        r = self.one("SELECT COALESCE(SUM(tokens_in+tokens_out),0) n FROM usage WHERE key_id=? AND ts>=?",
                     (key_id, since))
        return r["n"] if r else 0

    def log_event(self, type, detail="", *, level="info", pool=None, provider=None, key_id=None,
                  job_id=None, ts=None):
        from .G1e_redaction import redact
        self.execute("INSERT INTO events(ts,level,type,pool,provider,key_id,detail,job_id) VALUES(?,?,?,?,?,?,?,?)",
                     (ts or time.time(), level, type, pool, provider, key_id, redact(detail)[:500], job_id))

    def events(self, limit=200, types=None):
        if types:
            q = ",".join("?" * len(types))
            return self.query(f"SELECT * FROM events WHERE type IN ({q}) ORDER BY id DESC LIMIT ?", (*types, limit))
        return self.query("SELECT * FROM events ORDER BY id DESC LIMIT ?", (limit,))

    # ----------------------------------------------------------- jobs
    def job(self, job_id):
        row = self.one("SELECT * FROM jobs WHERE job_id=?", (job_id,))
        if row:
            row["meta"] = json.loads(row.pop("meta_json") or "{}")
        return row

    def stages(self, job_id):
        return self.query("SELECT * FROM job_stages WHERE job_id=? ORDER BY started", (job_id,))
