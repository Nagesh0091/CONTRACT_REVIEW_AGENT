"""Step 9-11: measure retrieval quality.

For every contract and rule whose evidence exists, the gold clause is the chunk that holds the
gold evidence quote. Each retriever is searched with the rule's question (inside that one
contract). Metrics, averaged over all (contract, rule) cases:
    Recall@k     share of cases whose gold clause is in the top k
    Precision@k  relevant results in the top k / k   (one gold clause per case, so max = 1/k)
    MRR          mean of 1/rank of the gold clause
Then the SELF-CHECK extractor (rerank + up to 3 retries, extraction.py) is scored on:
    final accuracy       the chunk it finally picks is the gold clause
    absence detection    rules with no clause are reported "not_found"
    retry rate           share of rules that needed more than one attempt

Run:  python eval/eval_retrieval.py [--embedder tfidf|st] [--save reports/retrieval_results.json]
"""
import argparse
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from D_retrieval_and_extraction.D2_extraction import extract_all
from B_chunking.B2_ingest import ingest_folder
from D_retrieval_and_extraction.D1_retrieval import Retriever, SentenceTransformerEmbedder, TfidfEmbedder
from C_rulebook.C1_rulebook import load_rulebook

KS = (1, 3, 5)
METHODS = ("bm25", "vector", "hybrid")


def norm(t):
    return re.sub(r"\s+", " ", t.replace("\u2019", "'")).strip()


def gold_clause(chunks, quote):
    return next((c["clause_id"] for c in chunks if norm(quote) in norm(c["text"])), None)


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--embedder", default="tfidf", choices=["tfidf", "st"])
    ap.add_argument("--save")
    a = ap.parse_args(argv)

    questions = json.loads((ROOT / "data/questions/questions.json").read_text(encoding="utf-8"))
    rb = load_rulebook()
    sets = [("data/contracts/pdf", "F_eval_week1/F3_gold_labels.json"), ("data/contracts/synthetic", "F_eval_week1/F4_synthetic_gold.json")]
    cases, corpus, docs_all, absent = [], [], [], []      # cases: (doc, rule, gold clause)
    for folder, gold_file in sets:
        gold = json.loads((ROOT / gold_file).read_text(encoding="utf-8"))["contracts"]
        for doc in ingest_folder(ROOT / folder):
            if doc["file_name"] not in gold:
                continue
            corpus += doc["chunks"]
            docs_all.append(doc)
            for rule, g in gold[doc["file_name"]]["rules"].items():
                if g["evidence"]:
                    gc = gold_clause(doc["chunks"], g["evidence"])
                    if gc is None:
                        print(f"  note: {doc['file_name']} {rule} evidence is not inside an indexed chunk")
                        continue
                    cases.append((doc, rule, gc))
                else:
                    absent.append((doc, rule))

    texts = [c["index_text"] for c in corpus]
    embedder = (TfidfEmbedder() if a.embedder == "tfidf" else SentenceTransformerEmbedder()).fit(texts)
    qmap = {q["rule_id"]: q for q in questions}
    retrievers, results = {}, {}
    for qtype in ("question", "keyword_query"):
        for method in METHODS:
            hits, rr, per_rule = {k: 0 for k in KS}, 0.0, {}
            for doc, rule, gc in cases:
                key = (doc["doc_id"], method)
                if key not in retrievers:
                    retrievers[key] = Retriever(doc["chunks"], method, embedder)
                ranked = [c["clause_id"] for c, _ in retrievers[key].search(qmap[rule][qtype], k=max(KS))]
                rank = ranked.index(gc) + 1 if gc in ranked else None
                for k in KS:
                    hits[k] += bool(rank and rank <= k)
                rr += 1 / rank if rank else 0
                per_rule.setdefault(rule, []).append(bool(rank and rank <= 3))
            n = len(cases)
            results[f"{qtype}/{method}"] = {
                **{f"recall@{k}": round(hits[k] / n, 3) for k in KS},
                **{f"precision@{k}": round(hits[k] / (n * k), 3) for k in KS},
                "mrr": round(rr / n, 3),
                "weakest_rules_at3": {r: round(sum(v) / len(v), 2) for r, v in sorted(per_rule.items())
                                      if sum(v) / len(v) < 1.0}}

    # ---- self-check extractor (rerank + retries)
    selfcheck = {}
    for method in METHODS:
        right = used_retry = 0
        absent_ok = 0
        by_doc = {}
        for doc in docs_all:
            by_doc[doc["doc_id"]] = extract_all(Retriever(doc["chunks"], method, embedder), rb, questions, doc["full_text"])
        for doc, rule, gc in cases:
            r = by_doc[doc["doc_id"]][rule]
            right += r.clause_id == gc
            used_retry += r.attempts > 1
        for doc, rule in absent:
            absent_ok += by_doc[doc["doc_id"]][rule].status == "not_found"
        selfcheck[method] = {"final_accuracy": round(right / len(cases), 3),
                             "absence_detection": round(absent_ok / len(absent), 3) if absent else None,
                             "retry_rate": round(used_retry / len(cases), 3)}

    print(f"\nRetrieval over {len(cases)} (contract, rule) cases from {len(docs_all)} contracts, embedder={a.embedder}")
    head = f"{'query / method':<24}" + "".join(f"R@{k:<6}" for k in KS) + "".join(f"P@{k:<6}" for k in KS) + "MRR"
    print(head)
    for name, r in results.items():
        print(f"{name:<24}" + "".join(f"{r[f'recall@{k}']:<8.3f}" for k in KS)
              + "".join(f"{r[f'precision@{k}']:<8.3f}" for k in KS) + f"{r['mrr']:.3f}")
    print("\nRules that miss the top 3 sometimes (hybrid, question):")
    print(" ", results["question/hybrid"]["weakest_rules_at3"] or "none")
    print(f"\nSelf-check extractor (rerank + up to 3 retries); {len(absent)} cases where the clause is absent")
    for m, r in selfcheck.items():
        print(f"  {m:<7} final accuracy {r['final_accuracy']:.3f} | absence detection {r['absence_detection']} | retried {r['retry_rate']:.1%}")
    if a.save:
        Path(a.save).parent.mkdir(parents=True, exist_ok=True)
        Path(a.save).write_text(json.dumps({"cases": len(cases), "absent_cases": len(absent), "embedder": a.embedder,
                                            "results": results, "self_check": selfcheck}, indent=2))
    return results, selfcheck


if __name__ == "__main__":
    main()
