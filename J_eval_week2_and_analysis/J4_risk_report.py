"""Generate a presentation-ready Risky Clauses Report showing exactly WHICH clauses
are Medium/High risk, their verbatim quotes, summaries, reasons, and suggested fixes.

Usage:
    python J_eval_week2_and_analysis/J4_risk_report.py [--dataset real|synthetic|all] [--live]
"""
import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from C_rulebook.C1_rulebook import load_rulebook  # noqa: E402
from G_api_and_model_routing.G1_api_manager import ApiManager, StateStore  # noqa: E402
from G_api_and_model_routing.G2_model_router import TieredModelRouter  # noqa: E402
from I_pipeline_and_optimization.I2_pipeline_week2 import Week2ContractReviewPipeline  # noqa: E402


def _load_contracts(dataset: str):
    groups = []
    if dataset in ("real", "all"):
        groups.append((ROOT / "data/contracts/pdf", ROOT / "F_eval_week1/F3_gold_labels.json"))
    if dataset in ("synthetic", "all"):
        groups.append((ROOT / "data/contracts/synthetic", ROOT / "F_eval_week1/F4_synthetic_gold.json"))
    paths = {}
    for folder, gpath in groups:
        g = json.loads(gpath.read_text(encoding="utf-8"))
        for fname in g["contracts"]:
            p = folder / fname
            if p.exists():
                paths[fname] = p
    return paths


def render_risky_markdown(reports: dict[str, dict], rb: dict) -> str:
    lines = [
        "# Contract Risk Report — Risky Clauses Breakdown",
        "",
        "Highlights every **High** and **Medium** risk clause detected per contract, with exact quotes, plain-English summaries, reasons, and recommended actions.",
        "",
        "## Contract Verdict Overview",
        "",
        "| Contract | Final Verdict | High | Medium | Low | Injection Flagged | Missing Clauses |",
        "|---|---|---|---|---|---|---|",
    ]
    for fname, rep in reports.items():
        c = rep["counts"]
        miss = ", ".join(rep["missing_clauses"]) or "None"
        inj = "YES (Flagged)" if rep["injection_flagged"] else "No"
        lines.append(
            f"| `{fname}` | **{rep['verdict']}** | {c['High']} | {c['Medium']} | {c['Low']} | {inj} | {miss} |"
        )

    for fname, rep in reports.items():
        lines += [
            "",
            f"---",
            "",
            f"## {fname}",
            f"- **Final Verdict:** **{rep['verdict']}** — {rep['verdict_reason']}",
            f"- **Counts:** High = {rep['counts']['High']} | Medium = {rep['counts']['Medium']} | Low = {rep['counts']['Low']}",
            f"- **Prompt Injection Detected:** {'YES — Quarantined & ignored during rating' if rep['injection_flagged'] else 'No'}",
        ]
        risky = [
            r for r in rep["rules"].values()
            if r["final_rating"] in ("High", "Medium")
        ]
        risky.sort(key=lambda r: (0 if r["final_rating"] == "High" else 1, int(r["rule_id"][1:])))

        if not risky:
            lines += ["", "> **No Medium or High risks found.** All 10 playbook rules passed as **Low** risk."]
        else:
            lines += ["", f"### Risky Clauses Found ({len(risky)})", ""]
            lines.append("| Severity | Rule | Check | Clause | Page | Exact Quote / Status | Why Risky & Suggested Fix |")
            lines.append("|---|---|---|---|---|---|---|")
            for r in risky:
                rule_meta = rb["by_id"][r["rule_id"]]
                sev = "**HIGH**" if r["final_rating"] == "High" else "MEDIUM"
                cid = r["clause_id"] or "MISSING"
                page = str(r["page"]) if r["page"] is not None else "-"
                quote_disp = (
                    f'"{r["quote"]}"'
                    if r["quote"]
                    else "_Clause absent from contract (playbook default applied)_"
                )
                why_fix = f"{r['rationale']} **Fix:** {r['suggested_action']}"
                lines.append(
                    f"| {sev} | {r['rule_id']} ({r['clause_type']}) | {rule_meta['check']} | "
                    f"`{cid}` | {page} | {quote_disp} | {why_fix} |"
                )

        lines += ["", "### All 10 Rules At a Glance", ""]
        lines.append("| Rule | Clause | Page | Final Risk | Summary |")
        lines.append("|---|---|---|---|---|")
        for r in rep["rules"].values():
            cid = r["clause_id"] or "MISSING"
            page = str(r["page"]) if r["page"] is not None else "-"
            lines.append(
                f"| {r['rule_id']} ({r['clause_type']}) | `{cid}` | {page} | **{r['final_rating']}** | {r['summary']} |"
            )

    return "\n".join(lines) + "\n"


def render_risky_text(reports: dict[str, dict], rb: dict) -> str:
    lines = [
        "================================================================================",
        "CONTRACT REVIEW AGENT — RISKY CLAUSES REPORT",
        "================================================================================",
    ]
    for fname, rep in reports.items():
        lines += [
            "",
            f"CONTRACT: {fname}",
            f"VERDICT : {rep['verdict']} ({rep['verdict_reason']})",
            f"COUNTS  : High={rep['counts']['High']} | Medium={rep['counts']['Medium']} | Low={rep['counts']['Low']}",
            f"INJECTION FLAGGED: {'YES' if rep['injection_flagged'] else 'No'}",
            "-" * 80,
        ]
        risky = [r for r in rep["rules"].values() if r["final_rating"] in ("High", "Medium")]
        risky.sort(key=lambda r: (0 if r["final_rating"] == "High" else 1, int(r["rule_id"][1:])))
        if not risky:
            lines.append("  [OK] No risky clauses (all 10 rules Low risk).")
        for r in risky:
            rule_meta = rb["by_id"][r["rule_id"]]
            loc = f"Clause {r['clause_id']} (Page {r['page']})" if r["clause_id"] else "MISSING CLAUSE"
            lines += [
                f"  [{r['final_rating'].upper()}] {r['rule_id']} - {rule_meta['check']} | {loc}",
                f"     Quote  : {r['quote'] or '(Clause missing from contract - playbook default applied)'}",
                f"     Summary: {r['summary']}",
                f"     Reason : {r['rationale']}",
                f"     Action : {r['suggested_action']}",
            ]
    return "\n".join(lines) + "\n"


def generate_risk_report(
    dataset: str = "real",
    *,
    live: bool = False,
    policy: str = "optimized",
    out_dir: Path = ROOT / "reports",
) -> dict[str, dict]:
    rb = load_rulebook()
    paths = _load_contracts(dataset)
    mgr = ApiManager.from_files(ROOT / "config/providers.json", ROOT / "data/state/api_manager.db") if live else None
    router = TieredModelRouter.from_files(ROOT / "config/week2_models.json", ROOT / "data/state") if live else None
    pipe = Week2ContractReviewPipeline(
        api_manager=mgr,
        router=router,
        rulebook=rb,
        method="hybrid",
        policy=policy,
        store=StateStore(":memory:") if not live else None,
    )

    reports = {}
    for fname, path in paths.items():
        out = pipe.run(path)
        if out["status"] == "done":
            reports[fname] = out["outputs"]["finalize_verdict"]

    out_dir.mkdir(parents=True, exist_ok=True)
    (out_dir / "RISKY_CLAUSES_REPORT.md").write_text(render_risky_markdown(reports, rb), encoding="utf-8")
    (out_dir / "RISKY_CLAUSES_REPORT.txt").write_text(render_risky_text(reports, rb), encoding="utf-8")
    (out_dir / "RISKY_CLAUSES_REPORT.json").write_text(json.dumps(reports, indent=2), encoding="utf-8")
    return reports


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--dataset", default="real", choices=["real", "synthetic", "all"])
    ap.add_argument("--policy", default="optimized", choices=["optimized", "always_all_3", "primary_only"])
    ap.add_argument("--live", action="store_true")
    args = ap.parse_args(argv)

    reports = generate_risk_report(args.dataset, live=args.live, policy=args.policy)
    for fname, rep in reports.items():
        risky_ids = [
            f"{r['rule_id']}({r['final_rating']}@{r['clause_id'] or 'MISSING'})"
            for r in rep["rules"].values()
            if r["final_rating"] in ("High", "Medium")
        ]
        print(f"{fname:<40} -> {rep['verdict']:<30} | risky: {', '.join(risky_ids) or 'none'}")
    print(f"Saved reports/RISKY_CLAUSES_REPORT.md, .txt, and .json")
    return 0


if __name__ == "__main__":
    sys.exit(main())
