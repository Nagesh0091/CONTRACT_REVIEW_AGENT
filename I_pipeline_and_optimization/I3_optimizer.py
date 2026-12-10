"""Week 2 Optimizer: clause-level response cache, selective 3-layer escalation policy,
and model/policy benchmarking.

Why optimize:
  Running 3 LLM layers (Primary -> Judge 1 -> Judge 2) + quote extraction unconditionally
  on all 10 rules per contract takes up to 40 LLM calls per contract.
  With `ClauseReviewCache` + `optimized` escalation:
    - Missing clauses skip LLM calls entirely (deterministic General Rule 4 defaults).
    - Clean Low-risk clauses verified by deterministic rulebook math skip Judge 1 & Judge 2.
    - Judge 1 audits Medium/High/flagged/disagreed/unverified clauses.
    - Judge 2 runs ONLY on disagreements, High-risk confirmations, ambiguity, or injections.
    - Identical boilerplate clauses across contracts hit the SHA-256 clause cache.
"""
import hashlib
import json
import sqlite3
import time
from pathlib import Path
from typing import Any, Optional

from H_verification_and_agents.H1_schemas import RuleReviewResult
from G_api_and_model_routing.G2_model_router import LAYERS, TieredModelRouter
from H_verification_and_agents.H2_verify import norm


class ClauseReviewCache:
    """Thread-safe in-memory + optional SQLite cache keyed by (rule_id, clause_hash, policy, inj)."""

    def __init__(self, db_path: Optional[str | Path] = None):
        self._mem: dict[str, dict[str, Any]] = {}
        self._conn: Optional[sqlite3.Connection] = None
        if db_path is not None:
            p = Path(db_path)
            if str(db_path) != ":memory:":
                p.parent.mkdir(parents=True, exist_ok=True)
            self._conn = sqlite3.connect(str(db_path), check_same_thread=False)
            self._conn.execute(
                "CREATE TABLE IF NOT EXISTS clause_cache ("
                "cache_key TEXT PRIMARY KEY, payload_json TEXT NOT NULL, updated REAL NOT NULL)"
            )
            self._conn.commit()

    @staticmethod
    def make_key(rule_id: str, clause_text: str, policy: str, injection_flagged: bool) -> str:
        raw = f"{rule_id}|{policy}|{int(injection_flagged)}|{norm(clause_text)}"
        return hashlib.sha256(raw.encode("utf-8")).hexdigest()

    def get(
        self, rule_id: str, clause_text: str, policy: str, injection_flagged: bool
    ) -> Optional[RuleReviewResult]:
        key = self.make_key(rule_id, clause_text, policy, injection_flagged)
        data = self._mem.get(key)
        if data is None and self._conn is not None:
            row = self._conn.execute("SELECT payload_json FROM clause_cache WHERE cache_key=?", (key,)).fetchone()
            if row:
                data = json.loads(row[0])
                self._mem[key] = data
        if data is None:
            return None
        cloned = RuleReviewResult.model_validate(data)
        for tr in cloned.traces:
            tr.cached = True
            tr.latency_ms = 0.0
        return cloned

    def put(
        self,
        rule_id: str,
        clause_text: str,
        policy: str,
        injection_flagged: bool,
        result: RuleReviewResult,
    ) -> None:
        key = self.make_key(rule_id, clause_text, policy, injection_flagged)
        payload = result.model_dump()
        self._mem[key] = payload
        if self._conn is not None:
            self._conn.execute(
                "INSERT OR REPLACE INTO clause_cache(cache_key, payload_json, updated) VALUES(?,?,?)",
                (key, json.dumps(payload), time.time()),
            )
            self._conn.commit()

    def size(self) -> int:
        if self._conn is not None:
            row = self._conn.execute("SELECT COUNT(*) FROM clause_cache").fetchone()
            return int(row[0]) if row else len(self._mem)
        return len(self._mem)

    def clear(self) -> None:
        self._mem.clear()
        if self._conn is not None:
            self._conn.execute("DELETE FROM clause_cache")
            self._conn.commit()


def recommend_model_order(router: TieredModelRouter) -> dict[str, list[dict[str, Any]]]:
    """Inspect runtime EWMA latency & error rate across all 3 layers and return sorted recommendations."""
    snap = router.snapshot()
    recommendations: dict[str, list[dict[str, Any]]] = {}
    for layer in LAYERS:
        entries = []
        for p in snap.get(layer, []):
            calls = p["calls"] or 0
            err_rate = (p["errors"] / calls) if calls else 0.0
            lat = p["latency_ms"] if p["latency_ms"] is not None else 9999.0
            # Lower score is better: prioritize healthy status, low error rate, low latency
            status_penalty = 0.0 if p["status"] == "healthy" else 10000.0
            score = status_penalty + (err_rate * 5000.0) + lat
            entries.append(
                {
                    "name": p["name"],
                    "status": p["status"],
                    "calls": calls,
                    "error_rate": round(err_rate, 3),
                    "ewma_latency_ms": round(lat, 2) if p["latency_ms"] is not None else None,
                    "priority": p["priority"],
                    "rank_score": round(score, 2),
                }
            )
        entries.sort(key=lambda x: (x["rank_score"], x["priority"]))
        recommendations[layer] = entries
    return recommendations
