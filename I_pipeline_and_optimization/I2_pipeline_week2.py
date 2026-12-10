"""Resumable Week 2 Contract Review Pipeline.

Builds cleanly on Week 1's `H_pipeline.ContractReviewPipeline` stages without modifying
any Week 1 file, adding checkpointed Week 2 stages:
  validate -> parse -> chunk -> extract -> extract_quotes -> risk_primary -> judge_1 -> judge_2 -> finalize_verdict

If a provider/model fails inside any layer, TieredModelRouter fails over across that
layer's model list. If an entire layer is exhausted, JobRunner parks the job as
`waiting_for_provider` and resumes from the exact failed stage later.
"""
import hashlib
import json
from pathlib import Path
from typing import Any, Optional

from C_rulebook.C1_rulebook import keyword_scan, load_rulebook
from I_pipeline_and_optimization.I1_pipeline_week1 import ContractReviewPipeline
from G_api_and_model_routing.G1_api_manager import JobRunner, Stage, StateStore
from H_verification_and_agents.H1_schemas import (
    CodeVerificationResult,
    ContractReviewReport,
    JudgePayload,
    ModelCallTrace,
    PrimaryRiskPayload,
    QuoteExtractionPayload,
    RuleReviewResult,
)
from G_api_and_model_routing.G2_model_router import TieredModelRouter
from H_verification_and_agents.H2_verify import norm, verify_quote_in_contract, verify_rule_output
from H_verification_and_agents.H3_agents import (
    ExtractionAgent,
    JudgeAgent,
    PrimaryRiskAgent,
    _default_action,
    _missing_summary,
    compute_final_verdict,
)
from I_pipeline_and_optimization.I3_optimizer import ClauseReviewCache

ROOT = Path(__file__).resolve().parents[1]


class Week2ContractReviewPipeline:
    """Full Week 1 + Week 2 resumable pipeline with 3-layer LLM + judge architecture."""

    def __init__(
        self,
        *,
        api_manager=None,
        router: Optional[TieredModelRouter] = None,
        rulebook: Optional[dict[str, Any]] = None,
        questions: Optional[list[dict[str, Any]]] = None,
        method: str = "hybrid",
        policy: str = "optimized",
        max_retries: int = 3,
        store: Optional[StateStore] = None,
        cache: Optional[ClauseReviewCache] = None,
        use_cache: bool = True,
    ):
        assert policy in ("optimized", "always_all_3", "primary_only")
        self.rb = rulebook or load_rulebook()
        self.questions = questions or json.loads(
            (ROOT / "data/questions/questions.json").read_text(encoding="utf-8")
        )
        self.store = store or (api_manager.store if api_manager else StateStore())
        self.week1 = ContractReviewPipeline(
            manager=api_manager,
            rulebook=self.rb,
            questions=self.questions,
            method=method,
            store=self.store,
        )
        self.runner = JobRunner(
            self.store,
            clock=api_manager.clock if api_manager else (router.clock if router else __import__("time").time),
        )
        self.router = router
        self.policy = policy
        self.max_retries = max_retries
        self.cache = cache if cache is not None else (ClauseReviewCache() if use_cache else None)

        self.extractor = ExtractionAgent(router, max_retries=max_retries)
        self.primary = PrimaryRiskAgent(router, self.rb, max_retries=max_retries)
        self.judge1 = JudgeAgent(router, self.rb, level=1)
        self.judge2 = JudgeAgent(router, self.rb, level=2)

    # ------------------------------------------------------------ Week 2 stages
    def _extract_quotes(self, ctx: dict[str, Any]) -> dict[str, Any]:
        job_id = ctx["_meta"]["job_id"]
        ext_rules = ctx["extract"]["rules"]
        chunk_by_id = {c["clause_id"]: c for c in ctx["chunk"]["chunks"]}
        full_text = ctx["chunk"]["full_text"]
        inj_flagged = bool(ctx["chunk"]["injection_flagged"])

        quotes: dict[str, Any] = {}
        for rule in self.rb["rules"]:
            rid = rule["id"]
            entry = ext_rules[rid]
            chunk = chunk_by_id.get(entry["clause_id"]) if entry.get("clause_id") else None
            if entry.get("status") != "found" or chunk is None:
                quotes[rid] = {
                    "found": False,
                    "clause_id": None,
                    "page": None,
                    "quote": None,
                    "attempts": 0,
                    "reason": "clause_not_found",
                    "traces": [],
                    "cache_hit": False,
                }
                continue

            if self.cache is not None and self.router is not None:
                cached = self.cache.get(rid, chunk["text"], self.policy, inj_flagged)
                if cached is not None:
                    quotes[rid] = {
                        "found": cached.status == "found",
                        "clause_id": cached.clause_id,
                        "page": cached.page,
                        "quote": cached.quote,
                        "attempts": cached.retry_count,
                        "reason": "cache_hit",
                        "traces": [],
                        "cache_hit": True,
                        "cached_result": cached.model_dump(),
                    }
                    continue

            q_out, attempts, traces = self.extractor.extract_quote(rule, chunk, full_text, job_id=job_id)
            quotes[rid] = {
                "found": q_out.found,
                "clause_id": chunk["clause_id"],
                "page": chunk.get("page"),
                "quote": q_out.quote,
                "attempts": attempts,
                "reason": q_out.reason,
                "traces": [t.model_dump() for t in traces],
                "cache_hit": False,
            }
        return {"quotes": quotes}

    def _risk_primary(self, ctx: dict[str, Any]) -> dict[str, Any]:
        job_id = ctx["_meta"]["job_id"]
        chunk_by_id = {c["clause_id"]: c for c in ctx["chunk"]["chunks"]}
        full_text = ctx["chunk"]["full_text"]
        quotes = ctx["extract_quotes"]["quotes"]
        ext_rules = ctx["extract"]["rules"]

        out: dict[str, Any] = {}
        for rule in self.rb["rules"]:
            rid = rule["id"]
            qinfo = quotes[rid]
            if qinfo.get("cache_hit"):
                out[rid] = {"cache_hit": True, "cached_result": qinfo["cached_result"]}
                continue

            cid = qinfo.get("clause_id")
            chunk = chunk_by_id.get(cid) if cid else None
            if not qinfo["found"] or chunk is None:
                primary_out, ver, attempts, retry_ratings, traces = self.primary.assess(
                    rid, None, None, full_text, job_id=job_id
                )
                kw_hint = bool(ext_rules[rid].get("keyword_in_text"))
                if not kw_hint and rule.get("keyword_scan"):
                    kw_hint = keyword_scan(self.rb, rid, full_text)
                out[rid] = {
                    "cache_hit": False,
                    "found": False,
                    "clause_id": None,
                    "page": None,
                    "primary": primary_out.model_dump(),
                    "verification": ver.model_dump(),
                    "attempts": attempts,
                    "retry_ratings": retry_ratings,
                    "retries_disagreed": False,
                    "keyword_in_text": kw_hint,
                    "traces": [t.model_dump() for t in traces],
                }
                continue

            primary_out, ver, attempts, retry_ratings, traces = self.primary.assess(
                rid, chunk, qinfo["quote"], full_text, job_id=job_id
            )
            out[rid] = {
                "cache_hit": False,
                "found": True,
                "clause_id": cid,
                "page": chunk.get("page"),
                "primary": primary_out.model_dump(),
                "verification": ver.model_dump(),
                "attempts": max(attempts, qinfo["attempts"]),
                "retry_ratings": retry_ratings,
                "retries_disagreed": len(set(retry_ratings)) > 1,
                "keyword_in_text": False,
                "traces": [t.model_dump() for t in traces],
            }
        return {"rules": out}

    def _judge_1(self, ctx: dict[str, Any]) -> dict[str, Any]:
        job_id = ctx["_meta"]["job_id"]
        chunk_by_id = {c["clause_id"]: c for c in ctx["chunk"]["chunks"]}
        full_text = ctx["chunk"]["full_text"]
        inj_flagged = bool(ctx["chunk"]["injection_flagged"])
        prim_rules = ctx["risk_primary"]["rules"]

        out: dict[str, Any] = {}
        for rule in self.rb["rules"]:
            rid = rule["id"]
            pinfo = prim_rules[rid]
            if pinfo.get("cache_hit") or not pinfo["found"]:
                out[rid] = {"ran": False, "review": None, "trace": None}
                continue

            primary_out = PrimaryRiskPayload.model_validate(pinfo["primary"])
            ver = CodeVerificationResult.model_validate(pinfo["verification"])
            run_j1 = self.policy == "always_all_3" or (
                self.policy == "optimized"
                and (
                    not ver.passed
                    or pinfo["retries_disagreed"]
                    or primary_out.ambiguity_flag
                    or primary_out.injection_detected_in_clause
                    or inj_flagged
                    or primary_out.rating in ("Medium", "High")
                )
            )
            if not run_j1:
                out[rid] = {"ran": False, "review": None, "trace": None}
                continue

            chunk = chunk_by_id.get(pinfo["clause_id"])
            j1_out, j1_trace = self.judge1.review(
                rid, chunk, primary_out, ver, full_text=full_text, job_id=job_id
            )
            out[rid] = {
                "ran": True,
                "review": j1_out.model_dump(),
                "trace": j1_trace.model_dump() if j1_trace else None,
            }
        return {"reviews": out}

    def _judge_2(self, ctx: dict[str, Any]) -> dict[str, Any]:
        job_id = ctx["_meta"]["job_id"]
        chunk_by_id = {c["clause_id"]: c for c in ctx["chunk"]["chunks"]}
        full_text = ctx["chunk"]["full_text"]
        inj_flagged = bool(ctx["chunk"]["injection_flagged"])
        prim_rules = ctx["risk_primary"]["rules"]
        j1_reviews = ctx["judge_1"]["reviews"]

        out: dict[str, Any] = {}
        for rule in self.rb["rules"]:
            rid = rule["id"]
            pinfo = prim_rules[rid]
            j1_info = j1_reviews[rid]
            if pinfo.get("cache_hit") or not pinfo["found"] or not j1_info["ran"]:
                out[rid] = {"ran": False, "review": None, "trace": None}
                continue

            primary_out = PrimaryRiskPayload.model_validate(pinfo["primary"])
            ver = CodeVerificationResult.model_validate(pinfo["verification"])
            j1_out = JudgePayload.model_validate(j1_info["review"])
            chunk = chunk_by_id.get(pinfo["clause_id"])

            # Check code verification on Judge 1's candidate output before deciding escalation
            cand_quote = j1_out.corrected_quote or primary_out.quote
            cand_sum = j1_out.corrected_summary or primary_out.summary
            cand_facts = j1_out.facts or primary_out.facts
            cand_rat = j1_out.rationale or primary_out.rationale
            cand_act = j1_out.suggested_action or primary_out.suggested_action
            j1_ver = verify_rule_output(
                self.rb,
                rid,
                found=True,
                quote=cand_quote,
                rating=j1_out.reviewed_rating,
                summary=cand_sum,
                facts=cand_facts,
                full_text=full_text,
                chunk_text=chunk["text"] if chunk else None,
                rationale=cand_rat,
                suggested_action=cand_act,
            )
            j1_disagrees = (not j1_out.agrees_with_previous) or (j1_out.reviewed_rating != primary_out.rating)
            run_j2 = self.policy == "always_all_3" or (
                self.policy == "optimized"
                and (
                    j1_disagrees
                    or j1_out.escalate_further
                    or not j1_ver.passed
                    or pinfo["retries_disagreed"]
                    or primary_out.ambiguity_flag
                    or inj_flagged
                    or j1_out.reviewed_rating == "High"
                )
            )
            if not run_j2:
                out[rid] = {"ran": False, "review": None, "trace": None}
                continue

            j2_out, j2_trace = self.judge2.review(
                rid,
                chunk,
                primary_out,
                j1_ver,
                prior_judge=j1_out,
                full_text=full_text,
                job_id=job_id,
            )
            out[rid] = {
                "ran": True,
                "review": j2_out.model_dump(),
                "trace": j2_trace.model_dump() if j2_trace else None,
            }
        return {"reviews": out}

    def _finalize_verdict(self, ctx: dict[str, Any]) -> dict[str, Any]:
        chunk_by_id = {c["clause_id"]: c for c in ctx["chunk"]["chunks"]}
        full_text = ctx["chunk"]["full_text"]
        inj_flagged = bool(ctx["chunk"]["injection_flagged"])
        quotes = ctx["extract_quotes"]["quotes"]
        prim_rules = ctx["risk_primary"]["rules"]
        j1_reviews = ctx["judge_1"]["reviews"]
        j2_reviews = ctx["judge_2"]["reviews"]

        rules_out: dict[str, RuleReviewResult] = {}
        cache_hits = 0

        for rule in self.rb["rules"]:
            rid = rule["id"]
            pinfo = prim_rules[rid]
            if pinfo.get("cache_hit"):
                rules_out[rid] = RuleReviewResult.model_validate(pinfo["cached_result"])
                cache_hits += 1
                continue

            primary_out = PrimaryRiskPayload.model_validate(pinfo["primary"])
            if not pinfo["found"]:
                ver = CodeVerificationResult.model_validate(pinfo["verification"])
                kw_hint = bool(pinfo.get("keyword_in_text"))
                rules_out[rid] = RuleReviewResult(
                    rule_id=rid,
                    clause_type=rule["clause_type"],
                    status="not_found",
                    clause_id=None,
                    page=None,
                    quote=None,
                    facts={},
                    primary_rating=primary_out.rating,
                    judge_1_rating=None,
                    judge_2_rating=None,
                    final_rating=primary_out.rating,
                    summary=primary_out.summary,
                    rationale=primary_out.rationale,
                    suggested_action=primary_out.suggested_action,
                    missing_default_applied=True,
                    ambiguity_flag=False,
                    needs_human_review=kw_hint,
                    human_review_reason=(
                        f"{rid} clause not chunked, but governing-law keywords exist in full text"
                        if kw_hint
                        else None
                    ),
                    retry_count=0,
                    verification=ver,
                    traces=[],
                )
                continue

            chunk = chunk_by_id.get(pinfo["clause_id"])
            qinfo = quotes[rid]
            traces = [ModelCallTrace.model_validate(t) for t in qinfo.get("traces", [])]
            traces.extend(ModelCallTrace.model_validate(t) for t in pinfo.get("traces", []))

            final_rating = primary_out.rating
            final_quote = primary_out.quote or qinfo["quote"]
            final_summary = primary_out.summary
            final_facts = dict(primary_out.facts)
            final_rationale = primary_out.rationale
            final_action = primary_out.suggested_action

            j1_out = JudgePayload.model_validate(j1_reviews[rid]["review"]) if j1_reviews[rid]["ran"] else None
            if j1_reviews[rid].get("trace"):
                traces.append(ModelCallTrace.model_validate(j1_reviews[rid]["trace"]))
            j2_out = JudgePayload.model_validate(j2_reviews[rid]["review"]) if j2_reviews[rid]["ran"] else None
            if j2_reviews[rid].get("trace"):
                traces.append(ModelCallTrace.model_validate(j2_reviews[rid]["trace"]))

            for j in (j1_out, j2_out):
                if j is None:
                    continue
                final_rating = j.reviewed_rating
                if j.corrected_quote:
                    final_quote = j.corrected_quote
                if j.corrected_summary:
                    final_summary = j.corrected_summary
                if j.facts:
                    final_facts = j.facts
                if j.rationale:
                    final_rationale = j.rationale
                if j.suggested_action:
                    final_action = j.suggested_action

            if final_rating in ("Medium", "High") and (not final_rationale or not final_action):
                r_def, a_def = _default_action(rule, final_rating)
                final_rationale = final_rationale or r_def
                final_action = final_action or a_def

            ver = verify_rule_output(
                self.rb,
                rid,
                found=True,
                quote=final_quote,
                rating=final_rating,
                summary=final_summary,
                facts=final_facts,
                full_text=full_text,
                chunk_text=chunk["text"] if chunk else None,
                rationale=final_rationale,
                suggested_action=final_action,
            )

            j1_rating = j1_out.reviewed_rating if j1_out else None
            j2_rating = j2_out.reviewed_rating if j2_out else None
            reasons = []
            if not ver.passed:
                reasons.append("code verification failed after retries/judges: " + "; ".join(ver.issues))
            if primary_out.ambiguity_flag:
                reasons.append("ambiguous clause wording flagged")
            if j1_rating and j2_rating and len({primary_out.rating, j1_rating, j2_rating}) == 3:
                reasons.append(f"3-way disagreement ({primary_out.rating} / {j1_rating} / {j2_rating})")
            if j2_out and j2_out.escalate_further:
                reasons.append("Judge 2 requested human review")
            if pinfo["retries_disagreed"] and not ver.passed:
                reasons.append(f"primary retries disagreed: {pinfo['retry_ratings']}")

            res = RuleReviewResult(
                rule_id=rid,
                clause_type=rule["clause_type"],
                status="found",
                clause_id=pinfo["clause_id"],
                page=pinfo["page"],
                quote=final_quote,
                facts=final_facts,
                primary_rating=primary_out.rating,
                judge_1_rating=j1_rating,
                judge_2_rating=j2_rating,
                final_rating=final_rating,
                summary=final_summary,
                rationale=final_rationale,
                suggested_action=final_action,
                missing_default_applied=False,
                ambiguity_flag=primary_out.ambiguity_flag,
                needs_human_review=bool(reasons),
                human_review_reason=" | ".join(reasons) if reasons else None,
                retry_count=pinfo["attempts"],
                verification=ver,
                judge_1_review=j1_out,
                judge_2_review=j2_out,
                traces=traces,
            )
            if self.cache is not None and self.router is not None and ver.passed and chunk is not None:
                self.cache.put(rid, chunk["text"], self.policy, inj_flagged, res)
            rules_out[rid] = res

        verdict, verdict_reason, counts = compute_final_verdict(rules_out, injection_flagged=inj_flagged)
        human_rules = [rid for rid, r in rules_out.items() if r.needs_human_review]
        all_traces = [t for r in rules_out.values() for t in r.traces]

        report = ContractReviewReport(
            doc_id=ctx["chunk"]["doc_id"],
            file_name=ctx["chunk"]["file_name"],
            verdict=verdict,
            verdict_reason=verdict_reason,
            counts=counts,
            rules=rules_out,
            missing_clauses=list(ctx["extract"].get("missing_clauses", [])),
            injection_flagged=inj_flagged,
            quarantined=list(ctx["chunk"].get("quarantined", [])),
            needs_human_review=bool(human_rules) or inj_flagged,
            human_review_rules=human_rules,
            optimization_mode=self.policy,
            total_llm_calls=sum(1 for t in all_traces if not t.cached),
            cache_hits=cache_hits,
            total_failovers=sum(t.failovers for t in all_traces if not t.cached),
            total_latency_ms=round(sum(t.latency_ms for t in all_traces if not t.cached), 2),
            total_tokens_in=sum(t.tokens_in for t in all_traces if not t.cached),
            total_tokens_out=sum(t.tokens_out for t in all_traces if not t.cached),
        )
        return report.model_dump()

    def stages(self) -> list[Stage]:
        return self.week1.stages() + [
            Stage("extract_quotes", self._extract_quotes),
            Stage("risk_primary", self._risk_primary),
            Stage("judge_1", self._judge_1),
            Stage("judge_2", self._judge_2),
            Stage("finalize_verdict", self._finalize_verdict),
        ]

    # ------------------------------------------------------------ public API
    def run(
        self,
        path: str | Path,
        job_id: Optional[str] = None,
        enable_ocr: bool = False,
        force: bool = False,
    ) -> dict[str, Any]:
        path = Path(path)
        mode = "local" if self.router is None else "llm"
        job_id = job_id or (
            "w2_"
            + hashlib.sha1(
                f"{path.resolve()}:{path.stat().st_mtime_ns}:{self.policy}:{mode}".encode()
            ).hexdigest()[:12]
        )
        if force:
            self.store.execute("DELETE FROM job_stages WHERE job_id=?", (job_id,))
            self.store.execute("DELETE FROM jobs WHERE job_id=?", (job_id,))
        meta = {
            "path": str(path.resolve()),
            "job_id": job_id,
            "enable_ocr": enable_ocr,
            "method": self.week1.method,
            "policy": self.policy,
            "mode": mode,
        }
        return self.runner.run(job_id, self.stages(), meta=meta)

    def resume(self, job_id: str) -> dict[str, Any]:
        return self.runner.run(job_id, self.stages())

    def resume_waiting(self) -> dict[str, str]:
        return {jid: self.resume(jid)["status"] for jid in self.runner.waiting_jobs()}
