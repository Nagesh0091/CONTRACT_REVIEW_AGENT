"""Run Week 2 Expected-vs-Predicted Clause Analysis across real and synthetic contracts.

Usage:
    python J_eval_week2_and_analysis/J2_analyze_clauses.py [--dataset real|synthetic|all] [--policy optimized|always_all_3|primary_only] [--local]
"""
import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from A_parsing.A2_file_parser import parse_file  # noqa: E402
from G_api_and_model_routing.G1_api_manager import ApiManager, StateStore  # noqa: E402
from G_api_and_model_routing.G2_model_router import TieredModelRouter  # noqa: E402
from H_verification_and_agents.H2_verify import norm  # noqa: E402
from I_pipeline_and_optimization.I2_pipeline_week2 import Week2ContractReviewPipeline  # noqa: E402
from J_eval_week2_and_analysis.J1_clause_analysis import analyze_contracts, save_analysis  # noqa: E402


def _load_dataset(kind: str):
    sets = []
    if kind in ("real", "all"):
        sets.append(("real", ROOT / "data/contracts/pdf", ROOT / "F_eval_week1/F3_gold_labels.json"))
    if kind in ("synthetic", "all"):
        sets.append(("synthetic", ROOT / "data/contracts/synthetic", ROOT / "F_eval_week1/F4_synthetic_gold.json"))
    merged_gold = {"contracts": {}}
    paths = {}
    for _, folder, gold_path in sets:
        g = json.loads(gold_path.read_text(encoding="utf-8"))
        for fname, info in g["contracts"].items():
            p = folder / fname
            if p.exists():
                merged_gold["contracts"][fname] = info
                paths[fname] = p
    return merged_gold, paths


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--dataset", default="all", choices=["real", "synthetic", "all"])
    ap.add_argument("--policy", default="optimized", choices=["optimized", "always_all_3", "primary_only"])
    ap.add_argument("--local", action="store_true", help="Run deterministic offline analyzer instead of live LLM pools")
    ap.add_argument("--no-cache", action="store_true")
    ap.add_argument("--save-json", default=str(ROOT / "reports/clause_expected_vs_predicted.json"))
    ap.add_argument("--save-md", default=str(ROOT / "reports/clause_expected_vs_predicted.md"))
    args = ap.parse_args(argv)

    gold_data, paths = _load_dataset(args.dataset)
    if args.local:
        mgr = None
        router = None
    else:
        mgr = ApiManager.from_files(ROOT / "config/providers.json", ROOT / "data/state/api_manager.db")
        router = TieredModelRouter.from_files(ROOT / "config/week2_models.json", ROOT / "data/state")

    pipe = Week2ContractReviewPipeline(
        api_manager=mgr,
        router=router,
        method="hybrid",
        policy=args.policy,
        store=StateStore(":memory:") if args.local else None,
        use_cache=not args.no_cache,
    )

    reports = {}
    full_texts = {}
    for fname, path in sorted(paths.items()):
        out = pipe.run(path)
        if out["status"] != "done":
            print(f"[WARN] {fname}: status={out['status']} error={out.get('error')}")
            continue
        reports[fname] = out["outputs"]["finalize_verdict"]
        parsed = parse_file(path, enable_ocr=False)
        full_texts[fname] = norm(" ".join(item["text"] for item in parsed["content"]))

    summary = analyze_contracts(gold_data, reports, full_texts)
    save_analysis(
        summary,
        args.save_json,
        args.save_md,
        title=f"Clause Expected vs Predicted ({args.dataset}, policy={args.policy}, local={args.local})",
    )
    print(f"Analyzed {summary.total_clauses} clauses across {len(reports)} contracts.")
    print(f"  Rating accuracy        : {summary.rating_accuracy:.1%}")
    print(f"  Primary-only accuracy  : {summary.primary_only_accuracy:.1%}")
    print(f"  Quote grounding rate   : {summary.quote_grounding_rate:.1%}")
    print(f"  Hallucination rate     : {summary.hallucination_rate:.1%}")
    print(f"  Missing-clause recall  : {summary.missing_clause_recall:.1%}")
    print(f"  Injection detection    : {summary.injection_detection_accuracy:.1%}")
    print(f"  Contract verdict acc   : {summary.verdict_accuracy:.1%}")
    print(f"Saved JSON -> {args.save_json}")
    print(f"Saved MD   -> {args.save_md}")
    return 0 if summary.rating_accuracy == 1.0 and summary.hallucination_rate == 0.0 else 1


if __name__ == "__main__":
    sys.exit(main())
