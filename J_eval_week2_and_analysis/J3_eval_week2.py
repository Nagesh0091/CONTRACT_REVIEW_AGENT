"""Week 2 Evaluation & Optimization Benchmark.

Measures accuracy, hallucination rate, escalation rate, LLM calls/contract,
and optimization gains across:
  - primary_only
  - always_all_3 (unoptimized 3-layer baseline)
  - optimized    (selective escalation + clause-level cache)

Usage:
    python J_eval_week2_and_analysis/J3_eval_week2.py [--dataset real|synthetic|all] [--local] [--save reports/week2_eval_results.json]
"""
import argparse
import json
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from A_parsing.A2_file_parser import parse_file  # noqa: E402
from G_api_and_model_routing.G1_api_manager import ApiManager, StateStore  # noqa: E402
from G_api_and_model_routing.G2_model_router import TieredModelRouter  # noqa: E402
from H_verification_and_agents.H2_verify import norm  # noqa: E402
from I_pipeline_and_optimization.I2_pipeline_week2 import Week2ContractReviewPipeline  # noqa: E402
from I_pipeline_and_optimization.I3_optimizer import ClauseReviewCache  # noqa: E402
from J_eval_week2_and_analysis.J1_clause_analysis import analyze_contracts  # noqa: E402


def _load(dataset: str):
    sets = []
    if dataset in ("real", "all"):
        sets.append((ROOT / "data/contracts/pdf", ROOT / "F_eval_week1/F3_gold_labels.json"))
    if dataset in ("synthetic", "all"):
        sets.append((ROOT / "data/contracts/synthetic", ROOT / "F_eval_week1/F4_synthetic_gold.json"))
    gold = {"contracts": {}}
    paths = {}
    for folder, gpath in sets:
        g = json.loads(gpath.read_text(encoding="utf-8"))
        for fname, info in g["contracts"].items():
            p = folder / fname
            if p.exists():
                gold["contracts"][fname] = info
                paths[fname] = p
    return gold, paths


def evaluate_policy(policy: str, gold: dict, paths: dict, *, mgr, router, use_cache: bool):
    cache = ClauseReviewCache() if use_cache else None
    pipe = Week2ContractReviewPipeline(
        api_manager=mgr,
        router=router,
        method="hybrid",
        policy=policy,
        store=StateStore(":memory:") if mgr is None else None,
        cache=cache,
        use_cache=use_cache,
    )
    reports = {}
    full_texts = {}
    t0 = time.perf_counter()
    for fname, path in sorted(paths.items()):
        out = pipe.run(path)
        if out["status"] == "done":
            reports[fname] = out["outputs"]["finalize_verdict"]
            parsed = parse_file(path, enable_ocr=False)
            full_texts[fname] = norm(" ".join(item["text"] for item in parsed["content"]))
    elapsed_ms = (time.perf_counter() - t0) * 1000.0
    summary = analyze_contracts(gold, reports, full_texts)
    llm_calls = sum(r["total_llm_calls"] for r in reports.values())
    cache_hits = sum(r["cache_hits"] for r in reports.values())
    failovers = sum(r["total_failovers"] for r in reports.values())
    return {
        "policy": policy,
        "use_cache": use_cache,
        "contracts_evaluated": len(reports),
        "total_clauses": summary.total_clauses,
        "rating_accuracy": summary.rating_accuracy,
        "primary_only_accuracy": summary.primary_only_accuracy,
        "clause_retrieval_accuracy": summary.clause_retrieval_accuracy,
        "quote_grounding_rate": summary.quote_grounding_rate,
        "hallucination_rate": summary.hallucination_rate,
        "missing_clause_recall": summary.missing_clause_recall,
        "injection_detection_accuracy": summary.injection_detection_accuracy,
        "verdict_accuracy": summary.verdict_accuracy,
        "escalation_rate": summary.escalation_rate,
        "llm_calls": llm_calls,
        "cache_hits": cache_hits,
        "failovers": failovers,
        "wall_time_ms": round(elapsed_ms, 2),
        "per_rule_accuracy": summary.per_rule_accuracy,
        "confusion_matrix": summary.confusion_matrix,
    }


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--dataset", default="all", choices=["real", "synthetic", "all"])
    ap.add_argument("--local", action="store_true")
    ap.add_argument("--save", default=str(ROOT / "reports/week2_eval_results.json"))
    args = ap.parse_args(argv)

    gold, paths = _load(args.dataset)
    mgr = None if args.local else ApiManager.from_files(ROOT / "config/providers.json", ROOT / "data/state/api_manager.db")
    router = None if args.local else TieredModelRouter.from_files(ROOT / "config/week2_models.json", ROOT / "data/state")

    benchmarks = {}
    for policy, use_cache in [("primary_only", False), ("always_all_3", False), ("optimized", True)]:
        res = evaluate_policy(policy, gold, paths, mgr=mgr, router=router, use_cache=use_cache)
        benchmarks[policy] = res
        print(
            f"[{policy:<12}] acc={res['rating_accuracy']:.1%} | verdict={res['verdict_accuracy']:.1%} | "
            f"halluc={res['hallucination_rate']:.1%} | esc={res['escalation_rate']:.1%} | "
            f"time={res['wall_time_ms']:.0f}ms"
        )

    out_path = Path(args.save)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(json.dumps({"dataset": args.dataset, "local": args.local, "benchmarks": benchmarks}, indent=2))
    print(f"Saved -> {out_path}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
