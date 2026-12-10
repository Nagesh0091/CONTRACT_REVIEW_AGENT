"""Resumable jobs and the pipeline running on managed API pools."""
import json
from pathlib import Path

import pytest

import M01_fakes as fakes
from G_api_and_model_routing.G1_api_manager import AuthError, JobRunner, NoProviderAvailable, ProviderUnavailable, Stage, StateStore
from M01_fakes import CALLS, SCRIPT, make_manager
from I_pipeline_and_optimization.I1_pipeline_week1 import ContractReviewPipeline

ROOT = Path(__file__).resolve().parents[1]
SAMPLE = ROOT / "data/contracts/synthetic/S04_marketing.pdf"
K = ["sk-aaaaaaaa1111", "sk-bbbbbbbb2222"]


def test_job_resumes_from_last_completed_stage():
    store, calls, state = StateStore(":memory:"), [], {"down": True}

    def s1(ctx): calls.append("s1"); return {"a": 1}

    def s2(ctx):
        calls.append("s2")
        if state["down"]:
            raise NoProviderAvailable("all providers down", pool="llm", retry_after=30)
        return {"b": ctx["s1"]["a"] + 1}

    def s3(ctx): calls.append("s3"); return {"c": ctx["s2"]["b"] + 1}

    stages, runner = [Stage("s1", s1), Stage("s2", s2), Stage("s3", s3)], JobRunner(store)
    r1 = runner.run("j1", stages, meta={"x": 1})
    assert r1["status"] == "waiting_for_provider" and r1["stages"] == {"s1": "done", "s2": "waiting"}
    assert r1["retry_after"] is not None
    state["down"] = False
    r2 = JobRunner(store).run("j1", stages)               # a NEW runner = simulates a process restart
    assert r2["status"] == "done" and r2["outputs"]["s3"] == {"c": 3}
    assert calls == ["s1", "s2", "s2", "s3"]               # s1 never re-ran
    assert any(e["type"] == "job_paused" for e in store.events())


def test_unexpected_error_marks_job_failed_after_attempts():
    store = JobRunner(StateStore(":memory:"), max_attempts=2)

    def boom(ctx): raise ValueError("bug")
    for _ in range(2):
        r = store.run("j", [Stage("x", boom)])
    assert r["status"] == "failed" and "bug" in r["error"]


def test_pipeline_end_to_end_local(monkeypatch):
    out = ContractReviewPipeline(None).run(SAMPLE)
    assert out["status"] == "done" and set(out["stages"]) == {"validate", "parse", "chunk", "extract"}
    ext = out["outputs"]["extract"]
    gold = json.loads((ROOT / "F_eval_week1/F4_synthetic_gold.json").read_text(encoding="utf-8"))["contracts"]["S04_marketing.pdf"]
    assert all(ext["rules"][r]["clause_id"] == g["clause_id"] for r, g in gold["rules"].items())


def test_pipeline_embedding_failover_keeps_job_running(monkeypatch):
    mgr2 = _real_parser_manager(monkeypatch, [("embeddings", "emb_a", 1, K[:1], {"options": {"dim": 64}}),
                                              ("embeddings", "emb_b", 2, K[1:], {"options": {"dim": 32}})])
    SCRIPT[("emb_a", K[0])] = [AuthError("revoked")]                 # first provider dies immediately
    out = ContractReviewPipeline(mgr2, method="hybrid").run(SAMPLE)
    assert out["status"] == "done"
    assert ("emb_b", K[1]) in CALLS
    ext = out["outputs"]["extract"]
    assert not ext["retrieval_degraded"] and len(ext["missing_clauses"]) == 0


def _real_parser_manager(monkeypatch, extra):
    from G_api_and_model_routing.G1_api_manager import ApiManager
    SCRIPT.clear(); CALLS.clear()
    cfg = {"settings": {"max_inline_wait": 0}, "pools": {
        "document": [{"name": "local_parser", "type": "local_parser"}], "embeddings": []}}
    for pool, name, prio, keys, ex in extra:
        monkeypatch.setenv(f"KEYS_{name.upper()}", ",".join(keys))
        cfg["pools"][pool].append({"name": name, "type": "fake", "priority": prio, "keys_env": [f"KEYS_{name.upper()}"], **ex})
    clock = fakes.Clock()
    return ApiManager.from_dict(cfg, store=StateStore(":memory:"), clock=clock, sleep=clock.sleep)


def test_pipeline_survives_total_embedding_outage_then_resumes(monkeypatch):
    mgr = _real_parser_manager(monkeypatch, [("embeddings", "emb_a", 1, K[:1], {"options": {"dim": 64}})])
    SCRIPT[("emb_a", K[0])] = [AuthError("x")]
    pipe = ContractReviewPipeline(mgr, method="hybrid")
    out = pipe.run(SAMPLE)
    # retrieval degrades to keyword search (BM25) instead of stopping the whole job
    assert out["status"] == "done" and out["outputs"]["extract"]["retrieval_degraded"] is True
    assert out["stages"]["parse"] == "done"


def test_pipeline_resumes_after_document_pool_outage(monkeypatch):
    from G_api_and_model_routing.G1_api_manager import ApiManager
    SCRIPT.clear(); CALLS.clear()
    clock = fakes.Clock()
    monkeypatch.setenv("KEYS_DOC", K[0])
    cfg = {"settings": {"max_inline_wait": 0, "failure_threshold": 1, "circuit_base_cooldown": 30},
           "pools": {"document": [{"name": "doc", "type": "fake_parser", "keys_env": ["KEYS_DOC"], "max_retries": 0}],
                     "embeddings": []}}
    mgr = ApiManager.from_dict(cfg, store=StateStore(":memory:"), clock=clock, sleep=clock.sleep)
    SCRIPT[("doc", K[0])] = [ProviderUnavailable("down")]
    pipe = ContractReviewPipeline(mgr, method="bm25")
    out = pipe.run(SAMPLE, job_id="jobA")
    assert out["status"] == "waiting_for_provider" and out["stages"] == {"validate": "done", "parse": "waiting"}
    assert pipe.resume_waiting() == {}                         # too early: provider still paused
    clock.advance(70)
    assert mgr.probe_due() == ["doc"]                          # monitor restores the provider
    assert pipe.resume_waiting() == {"jobA": "done"}           # parked job continues by itself
    final = pipe.runner.result("jobA")
    assert final["stages"] == {"validate": "done", "parse": "done", "chunk": "done", "extract": "done"}
    row = mgr.store.one("SELECT attempts FROM job_stages WHERE job_id='jobA' AND stage='validate'")
    assert row is not None and row["attempts"] == 1


def test_photo_goes_through_ocr_pool_with_failover(monkeypatch):
    from PIL import Image
    import tempfile
    path = Path(tempfile.mkdtemp()) / "scan.png"
    Image.new("L", (200, 80), 255).save(path)
    mgr = _real_parser_manager(monkeypatch, [])
    from G_api_and_model_routing.G1_api_manager import ApiManager
    SCRIPT.clear(); CALLS.clear()
    monkeypatch.setenv("KEYS_OCR_A", K[0]); monkeypatch.setenv("KEYS_OCR_B", K[1])
    cfg = {"settings": {"max_inline_wait": 0}, "pools": {
        "document": [{"name": "local_parser", "type": "local_parser"}], "embeddings": [],
        "ocr": [{"name": "ocr_a", "type": "fake", "priority": 1, "keys_env": ["KEYS_OCR_A"]},
                {"name": "ocr_b", "type": "fake", "priority": 2, "keys_env": ["KEYS_OCR_B"]}]}}
    clock = fakes.Clock()
    mgr = ApiManager.from_dict(cfg, store=StateStore(":memory:"), clock=clock, sleep=clock.sleep)
    SCRIPT[("ocr_a", K[0])] = [AuthError("revoked")]
    out = ContractReviewPipeline(mgr, method="bm25").run(path)
    assert out["status"] == "done"
    assert out["outputs"]["parse"]["content"][0]["text"] == "answer from ocr_b"      # failed over A -> B


def test_word_contract_goes_through_the_same_pipeline(tmp_path):
    """A .docx contract (one paragraph per line) must give the same clauses as the PDF."""
    import random
    import docx
    from C_rulebook.C1_rulebook import load_rulebook
    from E_synthetic.E1_synthetic_contracts import build_labeled_contract, layout
    c = build_labeled_contract(3, load_rulebook(), random.Random(7))
    pages, _, _ = layout(c)
    d = docx.Document()
    for line in (l for page in pages for l in page):
        d.add_paragraph(line)
    path = tmp_path / "contract.docx"
    d.save(path)
    out = ContractReviewPipeline(None).run(path)
    assert out["status"] == "done"
    rules = out["outputs"]["extract"]["rules"]
    for rid, quote in c["evidence"].items():
        if quote:
            assert quote.replace("\u2019", "'") in rules[rid]["text"].replace("\u2019", "'"), rid
        else:
            assert rules[rid]["status"] == "not_found", rid
