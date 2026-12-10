"""Week 2 tests: deterministic verifier, retry loop (>=3), 3-layer judge escalation, verdicts."""
import json
from pathlib import Path

import pytest

import M01_fakes as fakes
from M01_fakes import CALLS, SCRIPT
from C_rulebook.C1_rulebook import load_rulebook
from G_api_and_model_routing.G1_api_manager.G1g_providers.G1g1_base import Provider, ProviderResult, register_provider
from H_verification_and_agents.H1_schemas import ContractReviewReport
from G_api_and_model_routing.G2_model_router import TieredModelRouter
from H_verification_and_agents.H2_verify import split_sentences, verify_quote_in_contract, verify_rule_output, verify_summary_grounded
from H_verification_and_agents.H3_agents import MultiLayerReviewer, compute_final_verdict

RB = load_rulebook()
FULL_TEXT = (
    "3.1 Client shall pay each undisputed invoice within forty-five (45) days of receipt. "
    "Overdue amounts bear interest at 1.5% per month. "
    "4.2 Client may terminate for convenience on 45 days' written notice."
)
CHUNK_PAY = {
    "clause_id": "3.1",
    "page": 1,
    "text": "Client shall pay each undisputed invoice within forty-five (45) days of receipt. Overdue amounts bear interest at 1.5% per month.",
}


def test_verify_quote_and_summary_checks():
    ok, _ = verify_quote_in_contract("within forty-five (45) days of receipt", FULL_TEXT, CHUNK_PAY["text"])
    assert ok

    ok_bad, issues = verify_quote_in_contract("within sixty (60) days of receipt", FULL_TEXT, CHUNK_PAY["text"])
    assert not ok_bad and any("verbatim" in i for i in issues)

    # Decimal 1.5% must NOT break sentence counting
    assert len(split_sentences("Interest is 1.5% per month. Payment is due in 45 days.")) == 2

    sum_ok, _ = verify_summary_grounded(
        "Client must pay within 45 days of receipt.",
        "within forty-five (45) days of receipt",
        CHUNK_PAY["text"],
    )
    assert sum_ok

    sum_bad, s_issues = verify_summary_grounded(
        "Client must pay within 90 days of receipt.",
        "within forty-five (45) days of receipt",
        CHUNK_PAY["text"],
    )
    assert not sum_bad and any("90" in i for i in s_issues)


def test_verify_rule_output_catches_rulebook_mismatch_and_missing_rationale():
    # Facts say 45 days (>=30 -> Low), LLM says High -> caught!
    res = verify_rule_output(
        RB,
        "R7",
        found=True,
        quote="within forty-five (45) days of receipt",
        rating="High",
        summary="Payment is due within 45 days.",
        facts={"days": 45},
        full_text=FULL_TEXT,
        chunk_text=CHUNK_PAY["text"],
        rationale="",
        suggested_action="",
    )
    assert not res.passed
    assert not res.rating_matches_rulebook
    assert res.deterministic_rating == "Low"
    assert any("rationale" in i for i in res.issues)


def test_retry_loop_and_3layer_escalation_with_scripted_llms(monkeypatch):
    @register_provider("fake_scripted_agent")
    class FakeScriptedAgent(Provider):
        pools = {"llm"}

        def call(self, op, payload, api_key, timeout):
            CALLS.append((self.name, api_key))
            q = SCRIPT.get((self.name, "*"), [])
            txt = q.pop(0) if q else "{}"
            return ProviderResult({"text": txt, "model": self.options["chat_model"]}, 20, 20)

        def health_check(self, api_key, timeout):
            pass

    SCRIPT.clear()
    CALLS.clear()
    clock = fakes.Clock()
    monkeypatch.setenv("KEYS_AGENT", "sk-test-9999")
    cfg = {
        "settings": {"max_inline_wait": 0},
        "layers": {
            "primary": {"models": [{"name": "l1", "type": "fake_scripted_agent", "priority": 1, "keys_env": ["KEYS_AGENT"], "options": {"chat_model": "l1-small"}}]},
            "judge_1": {"models": [{"name": "l2", "type": "fake_scripted_agent", "priority": 1, "keys_env": ["KEYS_AGENT"], "options": {"chat_model": "l2-mid"}}]},
            "judge_2": {"models": [{"name": "l3", "type": "fake_scripted_agent", "priority": 1, "keys_env": ["KEYS_AGENT"], "options": {"chat_model": "l3-top"}}]},
        },
    }
    router = TieredModelRouter.from_dict(cfg, clock=clock, sleep=clock.sleep)

    # Sequence for R1 (45 days -> should be Medium):
    # 1. ExtractionAgent fails quote twice (paraphrased), succeeds on 3rd attempt!
    SCRIPT[("l1", "*")] = [
        json.dumps({"found": True, "quote": "Client can end contract on 45 days notice", "clause_id": "4.2"}),
        json.dumps({"found": True, "quote": "terminate whenever on forty-five days", "clause_id": "4.2"}),
        json.dumps({"found": True, "quote": "Client may terminate for convenience on 45 days' written notice.", "clause_id": "4.2"}),
        # 2. PrimaryRiskAgent: attempt 1 hallucinates quote; attempt 2 omits rationale; attempt 3 still misrates Low despite 45-day facts -> escalates to Judge 1 & Judge 2!
        json.dumps({"found": True, "quote": "bad quote", "facts": {"has_right": True, "notice_days": 45}, "rating": "Low", "summary": "45 days notice."}),
        json.dumps({"found": True, "quote": "Client may terminate for convenience on 45 days' written notice.", "facts": {"has_right": True, "notice_days": 45}, "rating": "Low", "summary": "Client can terminate with 45 days notice."}),
        json.dumps({"found": True, "quote": "Client may terminate for convenience on 45 days' written notice.", "facts": {"has_right": True, "notice_days": 45}, "rating": "Low", "summary": "Client can terminate with 45 days notice."}),
    ]
    # Judge 1 (Layer 2) catches that notice is 45 days -> Medium!
    SCRIPT[("l2", "*")] = [
        json.dumps({
            "agrees_with_previous": False,
            "reviewed_rating": "Medium",
            "quote_is_exact": True,
            "facts": {"has_right": True, "notice_days": 45, "fee_or_remaining_term": False},
            "summary_is_faithful": True,
            "rationale": "45 days falls in the 31-60 day Medium band.",
            "suggested_action": "Reduce notice to 30 days or less.",
            "confidence": 0.92,
            "issues": ["L1 misread 45 days as 20 days"],
            "escalate_further": True,
        })
    ]
    # Judge 2 (Layer 3) confirms Medium!
    SCRIPT[("l3", "*")] = [
        json.dumps({
            "agrees_with_previous": True,
            "reviewed_rating": "Medium",
            "quote_is_exact": True,
            "facts": {"has_right": True, "notice_days": 45, "fee_or_remaining_term": False},
            "summary_is_faithful": True,
            "rationale": "45 days falls in the 31-60 day Medium band.",
            "suggested_action": "Negotiate termination notice down to <= 30 days.",
            "confidence": 0.99,
            "issues": [],
            "escalate_further": False,
        })
    ]

    reviewer = MultiLayerReviewer(router, RB, policy="optimized", max_retries=3)
    chunk_r1 = {"clause_id": "4.2", "page": 1, "text": "Client may terminate for convenience on 45 days' written notice."}
    res, _ = reviewer.review_rule(
        "R1",
        {"status": "found", "clause_id": "4.2"},
        chunk_r1,
        FULL_TEXT,
    )
    assert res.retry_count == 3
    assert res.primary_rating == "Low"
    assert res.judge_1_rating == "Medium"
    assert res.judge_2_rating == "Medium"
    assert res.final_rating == "Medium"
    assert res.verification.passed


def test_missing_clause_uses_playbook_defaults_with_zero_llm_calls():
    reviewer = MultiLayerReviewer(None, RB, policy="optimized")
    res_r10, _ = reviewer.review_rule("R10", {"status": "not_found", "keyword_in_text": False}, None, "No law clause.")
    assert res_r10.final_rating == "High" and res_r10.missing_default_applied

    res_r6, _ = reviewer.review_rule("R6", {"status": "not_found", "keyword_in_text": False}, None, "No IP clause.")
    assert res_r6.final_rating == "Medium" and res_r6.missing_default_applied

    res_r2, _ = reviewer.review_rule("R2", {"status": "not_found", "keyword_in_text": False}, None, "No renewal.")
    assert res_r2.final_rating == "Low" and res_r2.missing_default_applied


def test_final_verdict_categories():
    reviewer = MultiLayerReviewer(None, RB, policy="optimized")

    def fake_rules(ratings):
        out = {}
        for rid, rat in ratings.items():
            r, _ = reviewer.review_rule(rid, {"status": "not_found", "keyword_in_text": False}, None, "")
            r.final_rating = rat
            out[rid] = r
        return out

    v_pass, _, _ = compute_final_verdict(fake_rules({f"R{i}": "Low" for i in range(1, 11)}))
    assert v_pass == "Pass"

    r_small = {f"R{i}": "Low" for i in range(1, 11)}
    r_small["R6"] = "Medium"
    v_small, _, _ = compute_final_verdict(fake_rules(r_small))
    assert v_small == "Pass with small risk (discuss)"

    r_mod = {f"R{i}": "Low" for i in range(1, 11)}
    for k in ("R1", "R2", "R6"):
        r_mod[k] = "Medium"
    v_mod, _, _ = compute_final_verdict(fake_rules(r_mod))
    assert v_mod == "Moderate risk, cannot pass"

    r_high = {f"R{i}": "Low" for i in range(1, 11)}
    r_high["R3"] = "High"
    v_high, _, _ = compute_final_verdict(fake_rules(r_high))
    assert v_high == "High risk, reject"
