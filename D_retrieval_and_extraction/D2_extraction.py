"""Week 1, step 7: pick ONE chunk per rule, check it, and retry when it looks wrong.

For each rule the extractor makes up to 3 attempts. Every retry CHANGES something
(an identical call would give an identical answer):

    attempt 1  the natural-language question,         top 3
    attempt 2  the rule's keyword query,              top 5
    attempt 3  question + keywords + synonyms,        top 8

Each attempt's candidates are RERANKED (retrieval score + rule-specific signal words +
word overlap with the question) and the best candidate is validated: it must contain the
wording a clause for that rule needs. The first valid candidate wins. After 3 failed
attempts the rule is reported as "not_found" (a missing clause), never guessed.
A counter of attempts is kept for every rule.
"""
import re
from dataclasses import dataclass, field

from D_retrieval_and_extraction.D1_retrieval import tokenize

# required: ALL must match (lower-case regex).  avoid: soft penalty.  boost: soft bonus.
SIGNALS = {
    "R1": {"required": [r"terminat", r"convenience"], "boost": [r"written notice", r"days"]},
    "R2": {"required": [r"renew|continues for|initial term"], "boost": [r"notice", r"automatic"]},
    "R3": {"required": [r"liab", r"exceed|limited to|aggregate|unlimited|cap\b"], "boost": [r"fees"]},
    "R4": {"required": [r"does not apply|except for|no exceptions|exception"], "boost": [r"gross negligence", r"confidential"]},
    "R5": {"required": [r"indemnif"], "avoid": [r"infring"], "boost": [r"each party|third-party"]},
    "R6": {"required": [r"infring|intellectual property"], "boost": [r"indemnif"]},
    "R7": {"required": [r"\bpay\b", r"days"], "boost": [r"invoice", r"receipt"]},
    "R8": {"required": [r"interest|late (fee|charge)|per month"], "boost": [r"overdue"]},
    "R9": {"required": [r"confidential", r"year|surviv|after termination|no confidentiality"], "boost": [r"mutual|each party"]},
    "R10": {"required": [r"governed by|governing law|laws of|jurisdiction"], "boost": [r"courts"]},
}
SYNONYMS = {
    "R1": "terminate convenience notice", "R2": "renew automatically non-renewal notice term",
    "R3": "limitation liability cap fees months aggregate", "R4": "exceptions carve-out gross negligence confidentiality indemnification",
    "R5": "indemnify third-party claims each party", "R6": "indemnify intellectual property infringe",
    "R7": "pay invoice days", "R8": "interest overdue late per month", "R9": "confidentiality years survive after termination",
    "R10": "governed laws jurisdiction courts",
}
ATTEMPT_PLAN = [("question", 3), ("keyword_query", 5), ("expanded", 8)]


def is_valid(rule_id, text):
    low = text.lower()
    return all(re.search(p, low) for p in SIGNALS[rule_id]["required"])


def rerank(rule_id, question, candidates):
    """candidates: [(chunk, retrieval_score)] -> same list sorted best first, with final scores."""
    sig, q = SIGNALS[rule_id], set(tokenize(question))
    top = max((s for _, s in candidates), default=0.0) or 1.0
    scored = []
    for chunk, score in candidates:
        low = chunk["text"].lower()
        final = 0.5 * (score / top)
        final += 1.0 if is_valid(rule_id, low) else 0.0
        final -= 0.4 * sum(bool(re.search(p, low)) for p in sig.get("avoid", []))
        final += 0.1 * sum(bool(re.search(p, low)) for p in sig.get("boost", []))
        toks = set(tokenize(chunk["text"]))
        final += 0.3 * len(q & toks) / (len(q) or 1)
        scored.append((chunk, final))
    return sorted(scored, key=lambda x: -x[1])


@dataclass
class RuleExtraction:
    rule_id: str
    status: str                       # "found" | "not_found"
    clause_id: str | None = None
    text: str | None = None
    attempts: int = 0                 # the retry counter
    log: list = field(default_factory=list)
    keyword_in_text: bool = False     # rule words exist somewhere but in no valid chunk

    def to_dict(self):
        return self.__dict__.copy()


def _query_for(plan, rule, q):
    if plan == "question":
        return q["question"]
    if plan == "keyword_query":
        return q["keyword_query"]
    return f"{q['question']} {q['keyword_query']} {SYNONYMS[rule['id']]}"


def extract_rule(retriever, rule, q, full_text="", rb=None, max_attempts=3):
    rid, res = rule["id"], RuleExtraction(rule["id"], "not_found")
    for plan, k in ATTEMPT_PLAN[:max_attempts]:
        res.attempts += 1
        query = _query_for(plan, rule, q)
        ranked = rerank(rid, q["question"], retriever.search(query, k=k))
        best = ranked[0][0] if ranked else None
        ok = best is not None and is_valid(rid, best["text"])
        res.log.append({"attempt": res.attempts, "strategy": plan, "k": k,
                        "top": best["clause_id"] if best is not None else None, "valid": ok})
        if ok and best is not None:
            res.status, res.clause_id, res.text = "found", best["clause_id"], best["text"]
            return res
    if rb is not None and rule.get("keyword_scan"):
        from C_rulebook.C1_rulebook import keyword_scan
        res.keyword_in_text = keyword_scan(rb, rid, full_text)
    return res


def extract_all(retriever, rb, questions, full_text=""):
    """{rule_id: RuleExtraction} for all 10 rules of ONE contract."""
    qmap = {q["rule_id"]: q for q in questions}
    return {r["id"]: extract_rule(retriever, r, qmap[r["id"]], full_text, rb) for r in rb["rules"]}
