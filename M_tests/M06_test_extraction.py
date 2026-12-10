"""Week 1 step 7: self-checking extraction with retries and reranking."""
import json
from pathlib import Path

import pytest

from D_retrieval_and_extraction.D2_extraction import ATTEMPT_PLAN, extract_all, extract_rule, is_valid, rerank
from B_chunking.B2_ingest import ingest_file
from D_retrieval_and_extraction.D1_retrieval import Retriever
from C_rulebook.C1_rulebook import load_rulebook

ROOT = Path(__file__).resolve().parents[1]
RB = load_rulebook()
QS = json.loads((ROOT / "data/questions/questions.json").read_text(encoding="utf-8"))
QMAP = {q["rule_id"]: q for q in QS}
RULE = RB["by_id"]


class ScriptedRetriever:
    """Returns different candidates per query so we can watch the retry logic."""

    def __init__(self, by_query_kind):
        self.by_kind, self.queries = by_query_kind, []

    def search(self, query, k=5):
        self.queries.append((query, k))
        n = len(self.queries)
        return self.by_kind[min(n, len(self.by_kind)) - 1]


def chunk(cid, text):
    return {"clause_id": cid, "text": text, "index_text": text}


GOOD = chunk("7.1", "Client shall pay each undisputed invoice within thirty (30) days of receipt.")
BAD = chunk("1.1", "Headings are for convenience only.")


def test_validator_signals():
    assert is_valid("R7", GOOD["text"]) and not is_valid("R7", BAD["text"])
    assert is_valid("R10", "This Agreement is governed by the laws of Delaware.")
    assert not is_valid("R3", "Neither party is liable for indirect or consequential loss.")


def test_first_attempt_accepted_when_valid():
    r = extract_rule(ScriptedRetriever([[(GOOD, 1.0)]]), RULE["R7"], QMAP["R7"])
    assert (r.status, r.attempts, r.clause_id) == ("found", 1, "7.1")


def test_retry_changes_query_and_recovers():
    ret = ScriptedRetriever([[(BAD, 1.0)], [(BAD, 1.0)], [(BAD, 0.9), (GOOD, 0.8)]])
    r = extract_rule(ret, RULE["R7"], QMAP["R7"])
    assert r.status == "found" and r.attempts == 3
    assert len({q for q, _ in ret.queries}) == 3                   # every retry used a different query
    assert [k for _, k in ret.queries] == [k for _, k in ATTEMPT_PLAN]   # and a wider net
    assert [l["valid"] for l in r.log] == [False, False, True]


def test_not_found_after_three_failed_attempts():
    r = extract_rule(ScriptedRetriever([[(BAD, 1.0)]]), RULE["R7"], QMAP["R7"])
    assert (r.status, r.attempts, r.clause_id) == ("not_found", 3, None)


def test_rerank_prefers_valid_candidate_over_higher_retrieval_score():
    ranked = rerank("R7", QMAP["R7"]["question"], [(BAD, 5.0), (GOOD, 3.0)])
    assert ranked[0][0]["clause_id"] == "7.1"


def test_r5_prefers_general_indemnity_over_ip_indemnity():
    general = chunk("6.1", "Each party shall indemnify the other against third-party claims arising from its negligence.")
    ip = chunk("6.2", "Supplier shall also indemnify Client against third-party claims that the Deliverables infringe intellectual property rights.")
    assert rerank("R5", QMAP["R5"]["question"], [(ip, 1.0), (general, 0.9)])[0][0]["clause_id"] == "6.1"
    assert rerank("R6", QMAP["R6"]["question"], [(general, 1.0), (ip, 0.9)])[0][0]["clause_id"] == "6.2"


def test_keyword_scan_flags_hidden_governing_law():
    r = extract_rule(ScriptedRetriever([[(BAD, 1.0)]]), RULE["R10"], QMAP["R10"],
                     full_text="... the contract is governed by something ...", rb=RB)
    assert r.status == "not_found" and r.keyword_in_text


@pytest.mark.parametrize("method", ["bm25", "vector", "hybrid"])
def test_synthetic_contract_all_ten_rules(method):
    gold = json.loads((ROOT / "F_eval_week1/F4_synthetic_gold.json").read_text(encoding="utf-8"))["contracts"]
    name = "S04_marketing.pdf"
    doc = ingest_file(ROOT / "data/contracts/synthetic" / name)
    found = extract_all(Retriever(doc["chunks"], method), RB, QS, doc["full_text"])
    for rule, g in gold[name]["rules"].items():
        expected = g["clause_id"]
        assert found[rule].clause_id == expected, (rule, found[rule].clause_id, expected)
