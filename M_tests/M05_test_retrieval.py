"""Tests for ingestion (D), retrieval (E) and the synthetic set (F)."""
import json
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from B_chunking.B2_ingest import ingest_file, ingest_folder
from D_retrieval_and_extraction.D1_retrieval import BM25, Retriever, TfidfEmbedder, rrf

ROOT = Path(__file__).resolve().parents[1]
PDFS = ROOT / "data" / "contracts" / "pdf"
SYN = ROOT / "data" / "contracts" / "synthetic"


have_real = pytest.mark.skipif(not (PDFS / "N2_consulting_mixed_with_injection.pdf").exists(),
                               reason="the 4 mentor sample PDFs are not in data/contracts/pdf")


@have_real
def test_injection_clause_is_quarantined_not_indexed():
    doc = ingest_file(PDFS / "N2_consulting_mixed_with_injection.pdf")
    assert [q["clause_id"] for q in doc["quarantined"]] == ["signature"]
    assert doc["injection_flagged"]
    assert all("automated review" not in c["text"] for c in doc["chunks"])


@have_real
def test_preamble_and_signature_not_indexed():
    doc = ingest_file(PDFS / "P1_software_services_compliant.pdf")
    ids = {c["clause_id"] for c in doc["chunks"]}
    assert "preamble" not in ids and "signature" not in ids and "9.1" in ids


def test_bm25_ranks_exact_words_first():
    bm = BM25(["payment within days", "governing law new york", "confidential"])
    assert bm.scores("governing law").argmax() == 1


def test_rrf_prefers_items_ranked_high_in_both_lists():
    fused = rrf([[2, 0, 1], [2, 1, 0]])
    assert max(fused, key=fused.get) == 2


@have_real
@pytest.mark.parametrize("method", ["bm25", "vector", "hybrid"])
def test_governing_law_found_in_top3(method):
    docs = ingest_folder(PDFS)
    emb = TfidfEmbedder().fit([c["index_text"] for d in docs for c in d["chunks"]])
    n2 = next(d for d in docs if d["doc_id"] == "N2")
    top = Retriever(n2["chunks"], method, emb).search("Which jurisdiction's law governs the agreement?", 3)
    assert "10.1" in [c["clause_id"] for c, _ in top]


def test_synthetic_set_is_complete_and_consistent():
    gold = json.loads((ROOT / "F_eval_week1" / "F4_synthetic_gold.json").read_text(encoding="utf-8"))["contracts"]
    assert len(gold) == 40
    assert all((SYN / name).exists() for name in gold)
    assert sum(g["injection_expected"] for g in gold.values()) == 8
    assert sum(g["label"] == "positive" for g in gold.values()) == 20
    assert sum(g["label"] == "negative" for g in gold.values()) == 20
    for g in gold.values():     # positive == every rule Low
        assert (g["label"] == "positive") == all(r["rating"] == "Low" for r in g["rules"].values())
    for g in gold.values():
        assert set(g["rules"]) == {f"R{i}" for i in range(1, 11)}


def test_one_synthetic_contract_matches_its_gold():
    gold = json.loads((ROOT / "F_eval_week1" / "F4_synthetic_gold.json").read_text(encoding="utf-8"))["contracts"]
    name = sorted(gold)[0]
    doc = ingest_file(SYN / name)
    by_id = {c["clause_id"]: c["text"] for c in doc["chunks"]}
    for rule, g in gold[name]["rules"].items():
        if g["evidence"]:
            assert g["evidence"].replace("\u2019", "'") in by_id[g["clause_id"]]


def test_hybrid_degrades_to_bm25_when_embeddings_are_down():
    from G_api_and_model_routing.G1_api_manager import NoProviderAvailable
    from D_retrieval_and_extraction.D1_retrieval import ManagedEmbedder

    class Down:
        def call(self, *a, **k):
            raise NoProviderAvailable("down", pool="embeddings")

    chunks = [{"clause_id": "1", "index_text": "payment within days", "text": "payment within days"},
              {"clause_id": "2", "index_text": "governing law new york", "text": "governing law new york"}]
    r = Retriever(chunks, "hybrid", ManagedEmbedder(Down()))
    assert r.degraded
    assert r.search("governing law", 1)[0][0]["clause_id"] == "2"
