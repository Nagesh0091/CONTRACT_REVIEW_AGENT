"""Deterministic code verifier (Week 2).

Plain code checks every LLM output before it is accepted:
  1. Verbatim quote exists in the contract (and in the retrieved chunk if supplied).
  2. Summary is 1-2 sentences and introduces no numbers/percentages/jurisdictions
     absent from the quote/chunk.
  3. Rating matches E_rulebook.rate(rb, rule_id, facts) when structured facts are given.
  4. Medium/High ratings include a rationale and suggested action (General Rule 7).
  5. Missing clauses follow General Rule 4 defaults (R2=Low, R6=Medium, R8=Low, else=High).
"""
import re
from typing import Any, Optional

from C_rulebook.C1_rulebook import _RATERS, rate
from H_verification_and_agents.H1_schemas import CodeVerificationResult, Rating

MIN_QUOTE_CHARS = 8
KNOWN_JURISDICTIONS = (
    "new york",
    "delaware",
    "england and wales",
    "england",
    "wales",
    "india",
    "singapore",
    "cayman islands",
    "ontario",
    "canada",
    "california",
)


def norm(text: str) -> str:
    """Normalize smart quotes, dashes, and whitespace (compatible with F_eval_week1/F1_score.py)."""
    if not text:
        return ""
    text = (
        text.replace("\u2019", "'")
        .replace("\u2018", "'")
        .replace("\u201c", '"')
        .replace("\u201d", '"')
        .replace("\u2013", "-")
        .replace("\u2014", "-")
    )
    return re.sub(r"\s+", " ", text).strip()


def split_sentences(text: str) -> list[str]:
    """Split English prose into sentences without breaking on decimals like 1.5% or 4.2."""
    cleaned = norm(text)
    if not cleaned:
        return []
    # Protect decimals/clause numbers (e.g. 1.5, 4.2) and common abbreviations
    protected = re.sub(r"(\d)\.(\d)", r"\1<DOT>\2", cleaned)
    for abbr in ("Pvt.", "Ltd.", "Inc.", "Co.", "LLP.", "No.", "Art.", "Sec.", "e.g.", "i.e."):
        protected = protected.replace(abbr, abbr.replace(".", "<DOT>"))
    parts = [p.replace("<DOT>", ".").strip() for p in re.split(r"(?<=[.!?])\s+", protected) if p.strip()]
    return parts


def verify_quote_in_contract(
    quote: Optional[str],
    full_text: str,
    chunk_text: Optional[str] = None,
) -> tuple[bool, list[str]]:
    """Return (ok, issues) verifying that `quote` is a verbatim substring of the source."""
    issues: list[str] = []
    nq = norm(quote or "")
    if not nq:
        return False, ["missing verbatim quote for a found clause"]
    if len(nq) < MIN_QUOTE_CHARS:
        return False, [f"quote too short ({len(nq)} chars < {MIN_QUOTE_CHARS}); must be a meaningful verbatim excerpt"]

    nfull = norm(full_text)
    if nq not in nfull:
        issues.append("quote does not appear verbatim in contract text")
    if chunk_text is not None:
        nchunk = norm(chunk_text)
        if nq not in nchunk:
            issues.append("quote does not appear verbatim in the retrieved clause chunk")
    return len(issues) == 0, issues


def _extract_numbers(text: str) -> set[str]:
    """Extract numeric literals (e.g., 30, 1.5, 5000) normalized without commas."""
    raw = re.findall(r"\b\d[\d,]*(?:\.\d+)?\b", text)
    return {r.replace(",", "") for r in raw}


def verify_summary_grounded(
    summary: str,
    quote: Optional[str],
    chunk_text: Optional[str] = None,
    *,
    is_missing: bool = False,
) -> tuple[bool, list[str]]:
    """Check summary length (1-2 sentences) and verify numbers/jurisdictions are grounded."""
    issues: list[str] = []
    sentences = split_sentences(summary)
    if not sentences:
        return False, ["summary is empty"]
    if len(sentences) > 2:
        issues.append(f"summary has {len(sentences)} sentences (must be 1 to 2 sentences)")

    if is_missing:
        return len(issues) == 0, issues

    ground = norm(" ".join(filter(None, [quote or "", chunk_text or ""])))
    if not ground:
        return False, issues + ["no source text available to ground summary"]

    # Every digit token in summary must appear in ground (allowing number words? check digits -> digits/words)
    ground_nums = _extract_numbers(ground)
    sum_nums = _extract_numbers(norm(summary))
    # Map common number words in ground so "thirty (30)" or "five" still passes if written as digit
    word_to_num = {
        "zero": "0", "one": "1", "two": "2", "three": "3", "four": "4", "five": "5",
        "six": "6", "seven": "7", "eight": "8", "nine": "9", "ten": "10",
        "eleven": "11", "twelve": "12", "fifteen": "15", "twenty": "20",
        "thirty": "30", "forty": "40", "forty-five": "45", "fifty": "50",
        "sixty": "60", "ninety": "90",
    }
    ground_low = ground.lower()
    for w, d in word_to_num.items():
        if re.search(rf"\b{re.escape(w)}\b", ground_low):
            ground_nums.add(d)

    ungrounded_nums = sorted(sum_nums - ground_nums)
    if ungrounded_nums:
        issues.append(f"summary introduces numbers not in source quote: {ungrounded_nums}")

    sum_low = norm(summary).lower()
    for jur in KNOWN_JURISDICTIONS:
        if re.search(rf"\b{re.escape(jur)}\b", sum_low) and jur not in ground_low:
            issues.append(f"summary introduces jurisdiction '{jur}' not found in source quote")

    return len(issues) == 0, issues


def compute_deterministic_rating(
    rb: dict[str, Any],
    rule_id: str,
    facts: Optional[dict[str, Any]],
    found: bool,
) -> Optional[Rating]:
    """Compute rulebook rating from facts when sufficient fields are present; else None."""
    if not found:
        return rb["by_id"][rule_id]["if_missing"]
    if not facts:
        if rule_id == "R6":
            return rate(rb, "R6", {"found": True})
        return None
    payload = {"found": True, **facts}
    try:
        return rate(rb, rule_id, payload)
    except (KeyError, TypeError, ValueError):
        return None


def verify_rule_output(
    rb: dict[str, Any],
    rule_id: str,
    *,
    found: bool,
    quote: Optional[str],
    rating: Rating,
    summary: str,
    facts: Optional[dict[str, Any]],
    full_text: str,
    chunk_text: Optional[str] = None,
    rationale: str = "",
    suggested_action: str = "",
) -> CodeVerificationResult:
    """Run all deterministic code checks for one rule's review output."""
    issues: list[str] = []

    if found:
        quote_ok, q_issues = verify_quote_in_contract(quote, full_text, chunk_text)
        issues.extend(q_issues)
    else:
        quote_ok = quote is None or not norm(quote)
        if not quote_ok:
            issues.append("missing clause must have null/empty quote")

    summary_ok, s_issues = verify_summary_grounded(summary, quote, chunk_text, is_missing=not found)
    issues.extend(s_issues)

    det_rating = compute_deterministic_rating(rb, rule_id, facts, found)
    if det_rating is not None and det_rating != rating:
        rating_ok = False
        issues.append(
            f"rating '{rating}' disagrees with deterministic rulebook threshold '{det_rating}' for facts={facts}"
        )
    else:
        rating_ok = True

    if rating in ("Medium", "High"):
        if not norm(rationale):
            issues.append(f"{rating} rating requires a rationale (general rule 7)")
        if not norm(suggested_action):
            issues.append(f"{rating} rating requires a suggested_action (general rule 7)")

    return CodeVerificationResult(
        passed=len(issues) == 0,
        quote_in_contract=quote_ok,
        summary_valid=summary_ok,
        rating_matches_rulebook=rating_ok,
        deterministic_rating=det_rating,
        issues=issues,
    )
