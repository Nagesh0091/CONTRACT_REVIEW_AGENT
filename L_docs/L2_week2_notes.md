# Decisions to defend in the interview (Week 2)

## 1. Three-Layer Judgment Hierarchy (Model -> Judge 1 -> Judge 2)
* **Layer 1 (`primary`) — Worker Model**: Fast, low-cost models (`llama-3.1-8b-instant`, `gemini-2.0-flash-lite`, `gpt-4.1-mini`, `claude-3-5-haiku-latest`, `llama3.1:8b`) extract the exact verbatim quote, structured rule facts, initial Low/Medium/High rating, and a 1-2 sentence summary.
* **Layer 2 (`judge_1`) — 1st Judge (one level higher)**: Higher-version models (`llama-3.3-70b-versatile`, `gemini-2.5-flash`, `gpt-4.1`, `claude-sonnet-4-20250514`, `qwen2.5:14b`) audit Layer 1's output against the playbook thresholds, verify Client-perspective consistency, and catch quote/summary drift.
* **Layer 3 (`judge_2`) — 2nd Judge (highest level)**: Flagship reasoning/frontier models (`claude-opus-4-1-20250805`, `gemini-2.5-pro`, `o3`, `openai/gpt-oss-120b`, `qwen2.5:32b`) resolve disagreements between Layer 1 and Judge 1, confirm High-risk rejections, resolve retry disagreements, and adjudicate prompt-injected or ambiguous clauses.

## 2. Independent Fallback Model Lists Per Layer
* Each layer owns its **own separate ordered list of models** in `config/week2_models.json` backed by `N_model_router.TieredModelRouter` and `K_api_manager.ApiManager`.
* Failover operates on **two levels**:
  1. **Transport/API failures** (`AuthError`, `QuotaExhausted`, `RateLimited`, `ProviderTimeout`, `ProviderUnavailable`, `BadRequest`): rotated across keys and failed over to the next `(provider, model)` in that layer's list.
  2. **Output/Schema failures** (malformed JSON or Pydantic `ValidationError`): automatically excludes the failing model for that call and fails over to the next model in the same layer's list so the operation never stops.

## 3. Deterministic Code Verifier (`O_verify.py`) + Retry Loop (>= 3 attempts)
* Every LLM quote is checked as an exact normalized substring of the contract and retrieved chunk.
* Every summary is checked for 1-2 sentence length and numeric/jurisdiction grounding against the quote.
* Extracted `facts` are cross-checked against `E_rulebook.rate(rb, rule_id, facts)`.
* Failing outputs trigger up to 3 retries with targeted verification feedback before escalating to Judge 1 / Judge 2 / human review.

## 4. Orchestrator Choice & Resumability
* Built as a plain-Python checkpointed state pipeline (`Q_week2_pipeline.py`) on `JobRunner` + `StateStore` rather than an opaque framework, because deterministic stage checkpointing lets a contract pause on a total layer outage (`waiting_for_provider`) and resume from the exact unfinished stage without losing prior LLM work.

## 5. Final Verdict Thresholds
* **Pass**: 0 High, 0 Medium (all 10 rules Low).
* **Pass with small risk (discuss)**: 0 High, 1-2 Medium.
* **Moderate risk, cannot pass**: 0 High, >= 3 Medium.
* **High risk, reject**: >= 1 High (confirmed after retries and Judge 2).

## 6. Optimization (`R_optimizer.py`)
* **Selective Escalation (`optimized` policy)**: Clean Low-risk clauses verified by deterministic rulebook math skip Judge 1 and Judge 2; missing clauses use General Rule 4 defaults with zero LLM calls; Judge 2 only runs on disagreements, High-risk confirmations, ambiguity, or injections.
* **Clause-Level SHA-256 Cache (`ClauseReviewCache`)**: Deduplicates identical boilerplate clauses across contracts.
