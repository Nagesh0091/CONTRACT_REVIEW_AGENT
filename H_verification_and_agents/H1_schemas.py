"""Pydantic v2 schemas for Week 2: extraction quotes, risk analysis, 3-layer judges,
verdicts, and expected-vs-predicted clause comparison.
"""
from typing import Any, Literal, Optional
from pydantic import BaseModel, Field

Rating = Literal["Low", "Medium", "High"]
LayerName = Literal["primary", "judge_1", "judge_2"]
VerdictCategory = Literal[
    "Pass",
    "Pass with small risk (discuss)",
    "Moderate risk, cannot pass",
    "High risk, reject",
]


class QuoteExtractionPayload(BaseModel):
    """Structured output returned by the exact-quote extraction step."""

    found: bool
    quote: Optional[str] = None
    clause_id: Optional[str] = None
    reason: str = ""


class PrimaryRiskPayload(BaseModel):
    """Structured output returned by Layer 1 (Primary Risk & Summary Model)."""

    found: bool
    quote: Optional[str] = None
    facts: dict[str, Any] = Field(default_factory=dict)
    rating: Rating
    summary: str = Field(..., min_length=1)
    rationale: str = ""
    suggested_action: str = ""
    ambiguity_flag: bool = False
    injection_detected_in_clause: bool = False


class JudgePayload(BaseModel):
    """Structured output returned by Layer 2 (1st Judge) and Layer 3 (2nd Judge)."""

    agrees_with_previous: bool
    reviewed_rating: Rating
    quote_is_exact: bool = True
    corrected_quote: Optional[str] = None
    facts: dict[str, Any] = Field(default_factory=dict)
    summary_is_faithful: bool = True
    corrected_summary: Optional[str] = None
    rationale: str = ""
    suggested_action: str = ""
    confidence: float = Field(default=0.85, ge=0.0, le=1.0)
    issues: list[str] = Field(default_factory=list)
    escalate_further: bool = False


class CodeVerificationResult(BaseModel):
    """Deterministic code verification checks run on every LLM output."""

    passed: bool
    quote_in_contract: bool
    summary_valid: bool
    rating_matches_rulebook: bool
    deterministic_rating: Optional[Rating] = None
    issues: list[str] = Field(default_factory=list)


class ModelCallTrace(BaseModel):
    """Execution telemetry for one LLM call across a layer's fallback list."""

    layer: LayerName
    provider: str
    model: str
    key_id: str = ""
    latency_ms: float = 0.0
    tokens_in: int = 0
    tokens_out: int = 0
    failovers: int = 0
    cached: bool = False
    models_tried: list[str] = Field(default_factory=list)


class RuleReviewResult(BaseModel):
    """Final verified decision for one rule (R1..R10) of one contract."""

    rule_id: str
    clause_type: str
    status: Literal["found", "not_found"]
    clause_id: Optional[str] = None
    page: Optional[int] = None
    quote: Optional[str] = None
    facts: dict[str, Any] = Field(default_factory=dict)
    primary_rating: Rating
    judge_1_rating: Optional[Rating] = None
    judge_2_rating: Optional[Rating] = None
    final_rating: Rating
    summary: str
    rationale: str = ""
    suggested_action: str = ""
    missing_default_applied: bool = False
    ambiguity_flag: bool = False
    needs_human_review: bool = False
    human_review_reason: Optional[str] = None
    retry_count: int = 0
    verification: CodeVerificationResult
    judge_1_review: Optional[JudgePayload] = None
    judge_2_review: Optional[JudgePayload] = None
    traces: list[ModelCallTrace] = Field(default_factory=list)


class ContractReviewReport(BaseModel):
    """Complete Week 2 review output for a single contract."""

    doc_id: str
    file_name: str
    verdict: VerdictCategory
    verdict_reason: str
    counts: dict[str, int]
    rules: dict[str, RuleReviewResult]
    missing_clauses: list[str] = Field(default_factory=list)
    injection_flagged: bool = False
    quarantined: list[dict[str, Any]] = Field(default_factory=list)
    needs_human_review: bool = False
    human_review_rules: list[str] = Field(default_factory=list)
    optimization_mode: str = "optimized"
    total_llm_calls: int = 0
    cache_hits: int = 0
    total_failovers: int = 0
    total_latency_ms: float = 0.0
    total_tokens_in: int = 0
    total_tokens_out: int = 0
    disclaimer: str = "Assistive contract review only. Not legal advice."


class ClauseComparisonRow(BaseModel):
    """Expected vs Predicted comparison for a single (contract, rule) clause."""

    contract: str
    label_type: str = "unknown"
    rule_id: str
    expected_clause_id: Optional[str] = None
    predicted_clause_id: Optional[str] = None
    clause_id_match: Optional[bool] = None
    expected_evidence: Optional[str] = None
    predicted_quote: Optional[str] = None
    quote_verified_in_contract: bool = True
    evidence_overlap_match: Optional[bool] = None
    expected_rating: Rating
    primary_rating: Rating
    judge_1_rating: Optional[Rating] = None
    judge_2_rating: Optional[Rating] = None
    predicted_rating: Rating
    rating_match: bool
    severity_delta: int = 0
    error_category: str = "correct"
    needs_human_review: bool = False
    summary: str = ""


class ClauseComparisonSummary(BaseModel):
    """Aggregated expected-vs-predicted metrics across all contracts and clauses."""

    total_clauses: int
    rating_accuracy: float
    primary_only_accuracy: float
    clause_retrieval_accuracy: Optional[float] = None
    quote_grounding_rate: float
    hallucination_rate: float
    missing_clause_recall: float
    injection_detection_accuracy: float
    verdict_accuracy: float
    escalation_rate: float
    per_rule_accuracy: dict[str, float]
    confusion_matrix: dict[str, dict[str, int]]
    error_breakdown: dict[str, int]
    rows: list[ClauseComparisonRow] = Field(default_factory=list)
