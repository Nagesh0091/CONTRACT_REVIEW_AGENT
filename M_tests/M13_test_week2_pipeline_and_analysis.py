"""Week 2 tests: end-to-end resumable Week 2 pipeline, optimizer cache, and clause expected-vs-predicted analysis."""
import json
from pathlib import Path

import M01_fakes as fakes
from M01_fakes import CALLS, SCRIPT
from A_parsing.A2_file_parser import parse_file
from C_rulebook.C1_rulebook import load_rulebook
from G_api_and_model_routing.G1_api_manager import ProviderUnavailable, StateStore
from G_api_and_model_routing.G1_api_manager.G1g_providers.G1g1_base import Provider, ProviderResult, register_provider
from G_api_and_model_routing.G2_model_router import TieredModelRouter
from H_verification_and_agents.H2_verify import norm
from I_pipeline_and_optimization.I2_pipeline_week2 import Week2ContractReviewPipeline
from I_pipeline_and_optimization.I3_optimizer import ClauseReviewCache, recommend_model_order
from J_eval_week2_and_analysis.J1_clause_analysis import analyze_contracts, render_markdown_report, save_analysis

ROOT = Path(__file__).resolve().parents[1]
RB = load_rulebook()


def test_week2_pipeline_on_4_real_contracts_local():
    gold = json.loads((ROOT / "F_eval_week1/F3_gold_labels.json").read_text(encoding="utf-8"))
    pipe = Week2ContractReviewPipeline(method="hybrid", policy="optimized", store=StateStore(":memory:"))

    reports = {}
    full_texts = {}
    for fname in gold["contracts"]:
        path = ROOT / "data/contracts/pdf" / fname
        out = pipe.run(path)
        assert out["status"] == "done"
        reports[fname] = out["outputs"]["finalize_verdict"]
        parsed = parse_file(path, enable_ocr=False)
        full_texts[fname] = norm(" ".join(item["text"] for item in parsed["content"]))

    summary = analyze_contracts(gold, reports, full_texts)
    assert summary.total_clauses == 40
    assert summary.rating_accuracy == 1.0
    assert summary.hallucination_rate == 0.0
    assert summary.missing_clause_recall == 1.0
    assert summary.injection_detection_accuracy == 1.0
    assert summary.verdict_accuracy == 1.0

    # Verify N2 flagged injection and still rated accurately
    assert reports["N2_consulting_mixed_with_injection.pdf"]["injection_flagged"] is True
    assert reports["N1_saas_many_violations.pdf"]["verdict"] == "High risk, reject"
    assert reports["P1_software_services_compliant.pdf"]["verdict"] == "Pass"


def test_week2_pipeline_pauses_on_judge1_outage_and_resumes(monkeypatch):
    @register_provider("fake_w2_resumable")
    class FakeW2Resumable(Provider):
        pools = {"llm"}

        def _next(self, key):
            CALLS.append((self.name, key))
            q = SCRIPT.get((self.name, key)) or SCRIPT.get((self.name, "*")) or []
            item = q.pop(0) if q else "ok"
            if isinstance(item, Exception):
                raise item
            return item

        def call(self, op, payload, api_key, timeout):
            self._next(api_key)
            content = payload["messages"][-1]["content"]
            # Return valid quote extraction or valid risk/judge JSON depending on prompt
            if "QuoteExtractionPayload" in content or "exact verbatim substring or null" in content:
                # Extract the clause text between <CONTRACT_CLAUSE> tags so quote is guaranteed verbatim
                inner = content.split("<CONTRACT_CLAUSE>\n")[1].split("\n</CONTRACT_CLAUSE>")[0].strip()
                txt = json.dumps({"found": True, "quote": inner, "clause_id": "1.1", "reason": "ok"})
            elif "PrimaryRiskPayload" in content:
                inner = content.split("<CONTRACT_CLAUSE>\n")[1].split("\n</CONTRACT_CLAUSE>")[0].strip()
                from H_verification_and_agents.H3_agents import local_extract_facts_and_quote
                rid = json.loads(content.split("Playbook Rule:\n")[1].split("\n\nVerified")[0])["rule_id"]
                facts, q = local_extract_facts_and_quote(rid, inner)
                from C_rulebook.C1_rulebook import rate
                rat = rate(RB, rid, {"found": True, **facts})
                txt = json.dumps({
                    "found": True,
                    "quote": q,
                    "facts": facts,
                    "rating": rat,
                    "summary": f"Clause specifies: {q}.",
                    "rationale": "Matches threshold." if rat != "Low" else "",
                    "suggested_action": "Negotiate." if rat != "Low" else "",
                })
            else:
                txt = json.dumps({
                    "agrees_with_previous": True,
                    "reviewed_rating": "Medium",
                    "quote_is_exact": True,
                    "summary_is_faithful": True,
                    "confidence": 0.95,
                })
            return ProviderResult({"text": txt, "model": self.options["chat_model"]}, 10, 10)

        def health_check(self, api_key, timeout):
            self._next(api_key)

    SCRIPT.clear()
    CALLS.clear()
    clock = fakes.Clock()
    monkeypatch.setenv("KEYS_RES", "sk-res-12345")
    cfg = {
        "settings": {"max_inline_wait": 0, "failure_threshold": 1, "circuit_base_cooldown": 30},
        "layers": {
            "primary": {"models": [{"name": "p1", "type": "fake_w2_resumable", "priority": 1, "keys_env": ["KEYS_RES"], "max_retries": 0, "options": {"chat_model": "m1"}}]},
            "judge_1": {"models": [{"name": "j1", "type": "fake_w2_resumable", "priority": 1, "keys_env": ["KEYS_RES"], "max_retries": 0, "options": {"chat_model": "m2"}}]},
            "judge_2": {"models": [{"name": "j2", "type": "fake_w2_resumable", "priority": 1, "keys_env": ["KEYS_RES"], "max_retries": 0, "options": {"chat_model": "m3"}}]},
        },
    }
    router = TieredModelRouter.from_dict(cfg, clock=clock, sleep=clock.sleep)
    # Judge 1 is down on first call!
    SCRIPT[("j1", "sk-res-12345")] = [ProviderUnavailable("judge_1 outage")]

    pipe = Week2ContractReviewPipeline(
        router=router,
        method="bm25",
        policy="optimized",
        store=StateStore(":memory:"),
        use_cache=False,
    )
    sample = ROOT / "data/contracts/pdf/N2_consulting_mixed_with_injection.pdf"
    out1 = pipe.run(sample, job_id="w2_resume_job")
    assert out1["status"] == "waiting_for_provider"
    assert out1["stages"]["risk_primary"] == "done"
    assert out1["stages"]["judge_1"] == "waiting"

    p1_calls_before = sum(1 for name, _ in CALLS if name == "p1")
    clock.advance(40)
    router.managers["judge_1"].probe_due()
    resumed = pipe.resume_waiting()
    assert resumed == {"w2_resume_job": "done"}
    # Primary layer did NOT re-run when resuming from judge_1!
    p1_calls_after = sum(1 for name, _ in CALLS if name == "p1")
    assert p1_calls_after == p1_calls_before


def test_clause_cache_and_report_export(tmp_path):
    cache = ClauseReviewCache(tmp_path / "cache.db")
    pipe = Week2ContractReviewPipeline(method="hybrid", policy="optimized", store=StateStore(":memory:"), cache=cache)
    p1 = ROOT / "data/contracts/pdf/P1_software_services_compliant.pdf"
    out = pipe.run(p1)
    assert out["status"] == "done"

    gold = json.loads((ROOT / "F_eval_week1/F3_gold_labels.json").read_text(encoding="utf-8"))
    sub_gold = {"contracts": {"P1_software_services_compliant.pdf": gold["contracts"]["P1_software_services_compliant.pdf"]}}
    summary = analyze_contracts(sub_gold, {"P1_software_services_compliant.pdf": out["outputs"]["finalize_verdict"]})
    save_analysis(summary, tmp_path / "analysis.json", tmp_path / "analysis.md")
    assert (tmp_path / "analysis.json").exists()
    assert "Clause Expected vs Predicted" in (tmp_path / "analysis.md").read_text(encoding="utf-8")


def test_optimizer_reduces_llm_calls_and_hits_cache(monkeypatch, tmp_path):
    @register_provider("fake_w2_opt")
    class FakeW2Opt(Provider):
        pools = {"llm"}

        def call(self, op, payload, api_key, timeout):
            CALLS.append((self.name, api_key))
            content = payload["messages"][-1]["content"]
            if "QuoteExtractionPayload" in content or "exact verbatim substring or null" in content:
                inner = content.split("<CONTRACT_CLAUSE>\n")[1].split("\n</CONTRACT_CLAUSE>")[0].strip()
                txt = json.dumps({"found": True, "quote": inner, "clause_id": None, "reason": "ok"})
            elif "PrimaryRiskPayload" in content:
                inner = content.split("<CONTRACT_CLAUSE>\n")[1].split("\n</CONTRACT_CLAUSE>")[0].strip()
                from H_verification_and_agents.H3_agents import local_extract_facts_and_quote
                from C_rulebook.C1_rulebook import rate
                rid = json.loads(content.split("Playbook Rule:\n")[1].split("\n\nVerified")[0])["rule_id"]
                facts, q = local_extract_facts_and_quote(rid, inner)
                rat = rate(RB, rid, {"found": True, **facts})
                txt = json.dumps({
                    "found": True,
                    "quote": q,
                    "facts": facts,
                    "rating": rat,
                    "summary": f"The contract states: \"{q.rstrip('.')}\".",
                    "rationale": "Matches threshold." if rat != "Low" else "",
                    "suggested_action": "Negotiate." if rat != "Low" else "",
                })
            else:
                txt = json.dumps({
                    "agrees_with_previous": True,
                    "reviewed_rating": "Low",
                    "quote_is_exact": True,
                    "summary_is_faithful": True,
                    "confidence": 0.95,
                })
            return ProviderResult({"text": txt, "model": self.options["chat_model"]}, 10, 10)

        def health_check(self, api_key, timeout):
            pass

    SCRIPT.clear()
    CALLS.clear()
    clock = fakes.Clock()
    monkeypatch.setenv("KEYS_OPT", "sk-opt-12345")
    cfg = {
        "settings": {"max_inline_wait": 0},
        "layers": {
            "primary": {"models": [{"name": "p1", "type": "fake_w2_opt", "priority": 1, "keys_env": ["KEYS_OPT"], "options": {"chat_model": "m1"}}]},
            "judge_1": {"models": [{"name": "j1", "type": "fake_w2_opt", "priority": 1, "keys_env": ["KEYS_OPT"], "options": {"chat_model": "m2"}}]},
            "judge_2": {"models": [{"name": "j2", "type": "fake_w2_opt", "priority": 1, "keys_env": ["KEYS_OPT"], "options": {"chat_model": "m3"}}]},
        },
    }
    router = TieredModelRouter.from_dict(cfg, clock=clock, sleep=clock.sleep)
    p1 = ROOT / "data/contracts/pdf/P1_software_services_compliant.pdf"

    pipe_full = Week2ContractReviewPipeline(
        router=router, method="bm25", policy="always_all_3", store=StateStore(":memory:"), use_cache=False
    )
    out_full = pipe_full.run(p1)["outputs"]["finalize_verdict"]

    cache = ClauseReviewCache(tmp_path / "opt_cache.db")
    pipe_opt = Week2ContractReviewPipeline(
        router=router, method="bm25", policy="optimized", store=StateStore(":memory:"), cache=cache
    )
    out_opt_1 = pipe_opt.run(p1)["outputs"]["finalize_verdict"]
    out_opt_2 = pipe_opt.run(p1, force=True)["outputs"]["finalize_verdict"]

    assert out_full["total_llm_calls"] >= 40
    assert out_opt_1["total_llm_calls"] < out_full["total_llm_calls"]
    assert out_opt_2["cache_hits"] == 10 and out_opt_2["total_llm_calls"] == 0

    recs = recommend_model_order(router)
    assert set(recs) == {"primary", "judge_1", "judge_2"}
    assert recs["primary"][0]["status"] == "healthy"


def test_risk_report_highlights_risky_clauses(tmp_path):
    from J_eval_week2_and_analysis.J4_risk_report import generate_risk_report

    reports = generate_risk_report("real", live=False, out_dir=tmp_path)
    assert len(reports) == 4
    assert (tmp_path / "RISKY_CLAUSES_REPORT.md").exists()
    assert (tmp_path / "RISKY_CLAUSES_REPORT.txt").exists()
    txt = (tmp_path / "RISKY_CLAUSES_REPORT.txt").read_text(encoding="utf-8")
    assert "N1_saas_many_violations.pdf" in txt and "[HIGH] R1" in txt
    assert "P1_software_services_compliant.pdf" in txt and "No risky clauses" in txt
