"""Durable contract-processing jobs. Every finished stage is saved to SQLite, so after a crash,
a restart or an API outage the job resumes from the last completed stage instead of starting over.

    runner = JobRunner(store)
    stages = [Stage("parse", fn1), Stage("chunk", fn2)]      # fn(ctx) -> JSON-serialisable output
    result = runner.run("job-1", stages, meta={"path": "c.pdf"})
    # status: done | waiting_for_provider | failed
"""
import json
import time
from dataclasses import dataclass
from typing import Callable

from .G1a_errors import NoProviderAvailable
from .G1e_redaction import redact


@dataclass
class Stage:
    name: str
    fn: Callable          # fn(ctx: dict) -> json-serialisable result; ctx[stage_name] holds earlier results


class JobRunner:
    def __init__(self, store, clock=time.time, max_attempts=3):
        self.store, self.clock, self.max_attempts = store, clock, max_attempts

    def _set_job(self, job_id, **fields):
        self.store.upsert("jobs", "job_id", job_id, updated=self.clock(), **fields)

    def run(self, job_id, stages, meta=None, ctx=None):
        """Run (or resume) a job. Never raises for provider outages: it parks the job instead."""
        if self.store.job(job_id) is None:
            self.store.upsert("jobs", "job_id", job_id, status="running", created=self.clock(),
                              meta_json=json.dumps(meta or {}))
        ctx = dict(ctx or {})
        ctx["_meta"] = (self.store.job(job_id) or {}).get("meta", meta or {})
        self._set_job(job_id, status="running", error=None, retry_after=None)
        done = {r["stage"]: r for r in self.store.stages(job_id) if r["status"] == "done"}
        for st in stages:
            if st.name in done:                                   # resume: reuse saved output
                ctx[st.name] = json.loads(done[st.name]["output_json"])
                continue
            self._set_job(job_id, current_stage=st.name)
            prev = self.store.one("SELECT attempts FROM job_stages WHERE job_id=? AND stage=?", (job_id, st.name))
            attempts = (prev["attempts"] if prev else 0) + 1
            self._save_stage(job_id, st.name, "running", attempts, started=self.clock())
            try:
                out = st.fn(ctx)
                self._save_stage(job_id, st.name, "done", attempts, output=json.dumps(out), finished=self.clock())
                ctx[st.name] = out
            except NoProviderAvailable as err:
                self._save_stage(job_id, st.name, "waiting", attempts - 1, error=redact(str(err)))
                self._set_job(job_id, status="waiting_for_provider", error=redact(str(err)),
                              retry_after=self.clock() + (err.retry_after or 60))
                self.store.log_event("job_paused", f"stage '{st.name}' waiting for a provider", level="warn",
                                     pool=err.pool, job_id=job_id)
                return self.result(job_id, ctx)
            except Exception as err:
                self._save_stage(job_id, st.name, "failed", attempts, error=redact(f"{type(err).__name__}: {err}"))
                final = attempts >= self.max_attempts
                self._set_job(job_id, status="failed" if final else "retryable", error=redact(str(err))[:300])
                return self.result(job_id, ctx)
        self._set_job(job_id, status="done", current_stage=None)
        return self.result(job_id, ctx)

    def _save_stage(self, job_id, stage, status, attempts, output=None, error=None, started=None, finished=None):
        row = self.store.one("SELECT 1 FROM job_stages WHERE job_id=? AND stage=?", (job_id, stage))
        if row is None:
            self.store.execute("INSERT INTO job_stages(job_id,stage,status,attempts,output_json,error,started,finished)"
                               " VALUES(?,?,?,?,?,?,?,?)", (job_id, stage, status, attempts, output, error,
                                                            started or self.clock(), finished))
        else:
            self.store.execute("UPDATE job_stages SET status=?, attempts=?, output_json=COALESCE(?,output_json),"
                               " error=?, finished=COALESCE(?,finished) WHERE job_id=? AND stage=?",
                               (status, attempts, output, error, finished, job_id, stage))

    def result(self, job_id, ctx=None):
        job = self.store.job(job_id)
        assert job is not None
        return {"job_id": job_id, "status": job["status"], "current_stage": job["current_stage"],
                "error": job["error"], "retry_after": job["retry_after"],
                "stages": {s["stage"]: s["status"] for s in self.store.stages(job_id)},
                "outputs": {k: v for k, v in (ctx or {}).items() if not k.startswith("_")}}

    def waiting_jobs(self, now=None):
        now = now or self.clock()
        return [j["job_id"] for j in self.store.query(
            "SELECT job_id FROM jobs WHERE status IN ('waiting_for_provider','retryable') AND COALESCE(retry_after,0)<=?",
            (now,))]
