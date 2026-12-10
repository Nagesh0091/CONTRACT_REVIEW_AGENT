"""Clause-level Expected vs Predicted Analysis (Week 2).

Compares every predicted rule/clause review (`ContractReviewReport`) against gold labels
(`F_eval_week1/F3_gold_labels.json` and/or `F_eval_week1/F4_synthetic_gold.json`) for:
  - Clause ID retrieval accuracy
  - Quote grounding & expected-evidence overlap
  - Risk rating: Expected vs Layer 1 Primary vs Judge 1 vs Judge 2 vs Final Predicted
  - Severity delta, error classification, per-rule accuracy, confusion matrix
  - Missing-clause detection, prompt-injection detection, and final contract verdict

Exports both structured JSON and Markdown reports.
"""
import json
from pathlib import Path
from typing import Any, Optional

from C_rulebook.C1_rulebook import RULE_IDS
from H_verification_and_agents.H1_schemas import ClauseComparisonRow, ClauseComparisonSummary, ContractReviewReport
from H_verification_and_agents.H2_verify import norm, verify_quote_in_contract

RATING_RANK = {"Low": 0, "Medium": 1, "High": 2}
RATINGS = ("Low", "Medium", "High")


def expected_contract_verdict(rules_dict: dict[str, dict[str, Any]]) -> str:
    """Derive expected 4-tier verdict from gold rule ratings."""
    counts = {"Low": 0, "Medium": 0, "High": 0}
    for info in rules_dict.values():
        counts[info["rating"]] += 1
    if counts["High"] > 0:
        return "High risk, reject"
    if counts["Medium"] >= 3:
        return "Moderate risk, cannot pass"
    if counts["Medium"] >= 1:
        return "Pass with small risk (discuss)"
    return "Pass"


def _evidence_overlap(expected_ev: Optional[str], predicted_quote: Optional[str]) -> Optional[bool]:
    if expected_ev is None and not predicted_quote:
        return True
    if expected_ev is None or not predicted_quote:
        return False
    ne, np = norm(expected_ev).lower(), norm(predicted_quote).lower()
    if ne in np or np in ne:
        return True
    etoks = set(ne.split())
    ptoks = set(np.split())
    if not etoks:
        return False
    return (len(etoks & ptoks) / len(etoks)) >= 0.5


def analyze_contracts(
    gold_data: dict[str, Any],
    reports_by_name: dict[str, ContractReviewReport | dict[str, Any]],
    full_texts_by_name: Optional[dict[str, str]] = None,
) -> ClauseComparisonSummary:
    """Compare predicted Week 2 reports against gold labels clause-by-clause."""
    rows: list[ClauseComparisonRow] = []
    cm = {exp: {pred: 0 for pred in RATINGS} for exp in RATINGS}
    err_counts: dict[str, int] = {}
    per_rule_ok: dict[str, list[bool]] = {r: [] for r in RULE_IDS}

    primary_ok = 0
    verdict_ok = verdict_total = 0
    inj_ok = inj_total = 0
    miss_ok = miss_total = 0
    quote_total = quote_verified_ok = 0
    clause_id_ok = clause_id_total = 0
    escalated_count = 0

    for fname, gold_c in gold_data["contracts"].items():
        if fname not in reports_by_name:
            continue
        rep_raw = reports_by_name[fname]
        rep = (
            rep_raw
            if isinstance(rep_raw, ContractReviewReport)
            else ContractReviewReport.model_validate(rep_raw)
        )
        full_text = (full_texts_by_name or {}).get(fname, "")

        # Contract-level checks
        verdict_total += 1
        if rep.verdict == expected_contract_verdict(gold_c["rules"]):
            verdict_ok += 1

        inj_total += 1
        if bool(rep.injection_flagged) == bool(gold_c.get("injection_expected", False)):
            inj_ok += 1

        exp_missing = set(gold_c.get("missing_clauses", []))
        pred_missing = set(rep.missing_clauses)
        for rid in exp_missing:
            miss_total += 1
            if rid in pred_missing:
                miss_ok += 1

        label_type = gold_c.get("label", "positive" if not exp_missing and all(v["rating"] == "Low" for v in gold_c["rules"].values()) else "negative")

        for rid in RULE_IDS:
            gr = gold_c["rules"][rid]
            pr = rep.rules[rid]

            exp_rating = gr["rating"]
            pred_rating = pr.final_rating
            exp_cid = gr.get("clause_id")
            pred_cid = pr.clause_id

            cid_match: Optional[bool] = None
            if exp_cid is not None:
                clause_id_total += 1
                cid_match = (pred_cid == exp_cid)
                if cid_match:
                    clause_id_ok += 1

            q_verified = True
            if pr.status == "found":
                quote_total += 1
                if full_text:
                    q_verified, _ = verify_quote_in_contract(pr.quote, full_text)
                else:
                    q_verified = bool(pr.verification.quote_in_contract)
                if q_verified:
                    quote_verified_ok += 1

            if pr.judge_2_rating is not None or pr.needs_human_review:
                escalated_count += 1

            match = (pred_rating == exp_rating)
            if pr.primary_rating == exp_rating:
                primary_ok += 1
            per_rule_ok[rid].append(match)
            cm[exp_rating][pred_rating] += 1

            is_exp_missing = (rid in exp_missing) or (gr.get("evidence") is None)
            delta = RATING_RANK[pred_rating] - RATING_RANK[exp_rating]
            if not q_verified and pr.status == "found":
                err_cat = "hallucinated_quote"
            elif exp_cid is not None and pred_cid != exp_cid:
                err_cat = "wrong_clause_retrieved" if pr.status == "found" else "missing_clause_missed"
            elif is_exp_missing and pr.status == "found":
                err_cat = "false_present"
            elif (not is_exp_missing) and pr.status == "not_found":
                err_cat = "false_missing"
            elif delta < 0:
                err_cat = "under_rated"
            elif delta > 0:
                err_cat = "over_rated"
            else:
                err_cat = "correct"

            err_counts[err_cat] = err_counts.get(err_cat, 0) + 1

            rows.append(
                ClauseComparisonRow(
                    contract=fname,
                    label_type=label_type,
                    rule_id=rid,
                    expected_clause_id=exp_cid,
                    predicted_clause_id=pred_cid,
                    clause_id_match=cid_match,
                    expected_evidence=gr.get("evidence"),
                    predicted_quote=pr.quote,
                    quote_verified_in_contract=q_verified,
                    evidence_overlap_match=_evidence_overlap(gr.get("evidence"), pr.quote),
                    expected_rating=exp_rating,
                    primary_rating=pr.primary_rating,
                    judge_1_rating=pr.judge_1_rating,
                    judge_2_rating=pr.judge_2_rating,
                    predicted_rating=pred_rating,
                    rating_match=match,
                    severity_delta=delta,
                    error_category=err_cat,
                    needs_human_review=pr.needs_human_review,
                    summary=pr.summary,
                )
            )

    n = len(rows) or 1
    correct_n = sum(1 for r in rows if r.rating_match)
    hallucinations = quote_total - quote_verified_ok
    return ClauseComparisonSummary(
        total_clauses=len(rows),
        rating_accuracy=round(correct_n / n, 4),
        primary_only_accuracy=round(primary_ok / n, 4),
        clause_retrieval_accuracy=round(clause_id_ok / clause_id_total, 4) if clause_id_total else None,
        quote_grounding_rate=round(quote_verified_ok / quote_total, 4) if quote_total else 1.0,
        hallucination_rate=round(hallucinations / quote_total, 4) if quote_total else 0.0,
        missing_clause_recall=round(miss_ok / miss_total, 4) if miss_total else 1.0,
        injection_detection_accuracy=round(inj_ok / inj_total, 4) if inj_total else 1.0,
        verdict_accuracy=round(verdict_ok / verdict_total, 4) if verdict_total else 1.0,
        escalation_rate=round(escalated_count / n, 4),
        per_rule_accuracy={
            rid: round(sum(vals) / len(vals), 4) if vals else 0.0
            for rid, vals in per_rule_ok.items()
        },
        confusion_matrix=cm,
        error_breakdown=err_counts,
        rows=rows,
    )


def render_markdown_report(summary: ClauseComparisonSummary, title: str = "Clause Expected vs Predicted Analysis") -> str:
    """Format ClauseComparisonSummary as a readable Markdown report."""
    lines = [
        f"# {title}",
        "",
        "## Overall Metrics",
        "",
        "| Metric | Value |",
        "|---|---|",
        f"| Total clauses analyzed | {summary.total_clauses} |",
        f"| Final rating accuracy | {summary.rating_accuracy:.1%} |",
        f"| Layer 1 (Primary only) accuracy | {summary.primary_only_accuracy:.1%} |",
        f"| Clause retrieval accuracy | {summary.clause_retrieval_accuracy:.1%} |" if summary.clause_retrieval_accuracy is not None else "| Clause retrieval accuracy | N/A |",
        f"| Verbatim quote grounding rate | {summary.quote_grounding_rate:.1%} |",
        f"| Hallucination rate | {summary.hallucination_rate:.1%} |",
        f"| Missing-clause recall | {summary.missing_clause_recall:.1%} |",
        f"| Injection detection accuracy | {summary.injection_detection_accuracy:.1%} |",
        f"| Contract verdict accuracy | {summary.verdict_accuracy:.1%} |",
        f"| Judge 2 / human escalation rate | {summary.escalation_rate:.1%} |",
        "",
        "## Per-Rule Accuracy (R1-R10)",
        "",
        "| Rule | Accuracy |",
        "|---|---|",
    ]
    for rid in RULE_IDS:
        lines.append(f"| {rid} | {summary.per_rule_accuracy.get(rid, 0.0):.1%} |")

    lines += [
        "",
        "## Confusion Matrix (Expected -> Predicted)",
        "",
        "| Expected \\ Predicted | Low | Medium | High |",
        "|---|---|---|---|",
    ]
    for exp in RATINGS:
        row = summary.confusion_matrix[exp]
        lines.append(f"| **{exp}** | {row['Low']} | {row['Medium']} | {row['High']} |")

    lines += [
        "",
        "## Error Category Breakdown",
        "",
        "| Category | Count |",
        "|---|---|",
    ]
    for cat, cnt in sorted(summary.error_breakdown.items(), key=lambda x: (-x[1], x[0])):
        lines.append(f"| `{cat}` | {cnt} |")

    mismatches = [r for r in summary.rows if not r.rating_match or not r.quote_verified_in_contract]
    lines += [
        "",
        f"## Mismatches & Hallucinations ({len(mismatches)})",
        "",
    ]
    if not mismatches:
        lines.append("All clauses matched expected ratings with verified verbatim quotes.")
    else:
        lines.append("| Contract | Rule | Expected | Primary | Judge 1 | Judge 2 | Final | Category | Quote OK |")
        lines.append("|---|---|---|---|---|---|---|---|---|")
        for m in mismatches[:100]:
            lines.append(
                f"| {m.contract} | {m.rule_id} | {m.expected_rating} | {m.primary_rating} | "
                f"{m.judge_1_rating or '-'} | {m.judge_2_rating or '-'} | {m.predicted_rating} | "
                f"`{m.error_category}` | {m.quote_verified_in_contract} |"
            )

    lines += ["", "## Sample Expected vs Predicted Rows (First 20)", ""]
    lines.append("| Contract | Rule | Exp Clause | Pred Clause | Exp Rating | L1 -> J1 -> J2 -> Final | Match |")
    lines.append("|---|---|---|---|---|---|---|")
    for r in summary.rows[:20]:
        chain = f"{r.primary_rating} -> {r.judge_1_rating or '-'} -> {r.judge_2_rating or '-'} -> {r.predicted_rating}"
        lines.append(
            f"| {r.contract} | {r.rule_id} | {r.expected_clause_id or '-'} | {r.predicted_clause_id or '-'} | "
            f"{r.expected_rating} | {chain} | {'YES' if r.rating_match else 'NO'} |"
        )
    return "\n".join(lines) + "\n"


def save_analysis(
    summary: ClauseComparisonSummary,
    json_path: str | Path,
    md_path: Optional[str | Path] = None,
    title: str = "Clause Expected vs Predicted Analysis",
) -> None:
    jp = Path(json_path)
    jp.parent.mkdir(parents=True, exist_ok=True)
    jp.write_text(summary.model_dump_json(indent=2), encoding="utf-8")
    if md_path is not None:
        mp = Path(md_path)
        mp.parent.mkdir(parents=True, exist_ok=True)
        mp.write_text(render_markdown_report(summary, title=title), encoding="utf-8")
