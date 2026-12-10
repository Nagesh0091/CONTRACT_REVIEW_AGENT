# Roadmap

Contract Review Agent: task list by week. Progress is tracked from the checkboxes in this file.
Weeks 1 and 2 are complete; Week 3 is planned.

## Week 1: Foundation (due 6 Dec)

- [x] Rule book converted to JSON and validated (51 boundary cases + 40 gold ratings) (`C_rulebook/`)
- [x] 10 questions, one per rule (`data/questions/questions.json`)
- [x] Secure multi-format file parser with safety limits (`A_parsing/`)
- [x] Prompt-injection detection and quarantine (N2 flagged, the other 3 contracts clean) (`B_chunking/`)
- [x] Clause splitter: numbered clauses with page numbers (`B_chunking/B1_chunking.py`)
- [x] Hybrid retrieval (BM25 + vector, RRF) returning one chunk per rule (`D_retrieval_and_extraction/D1_retrieval.py`)
- [x] Self-check extractor: validate, rerank, retry up to 3 times (`D_retrieval_and_extraction/D2_extraction.py`)
- [x] 40 synthetic contracts (20 positive, 20 negative) with the correct chunk marked per rule (`E_synthetic/`)
- [x] Retrieval evaluation: Recall@k, Precision@k, MRR (`F_eval_week1/F2_eval_retrieval.py`)
- [x] Gold labels and scoring script for the 4 sample contracts (`F_eval_week1/F1_score.py`, `F3_gold_labels.json`)
- [x] API manager (key rotation, failover, resumable jobs) and admin dashboard (`G_api_and_model_routing/`, `K_app/`)
- [x] Hardened upload filter (5 file families) (`A_parsing/A1_security.py`)

## Week 2: Core agents (due 13 Dec)

- [x] Pydantic schemas for clauses, ratings, judges, verdicts & analysis (`H_verification_and_agents/H1_schemas.py`)
- [x] Extraction agent: exact quotes for the 6 clause types with code check and retries (`H_verification_and_agents/H3_agents.py`)
- [x] Quote verifier: code check that every quote exists in the contract and summaries are grounded (`H_verification_and_agents/H2_verify.py`)
- [x] Risk analysis: 3-layer LLM + Judge hierarchy (`Model -> Judge 1 -> Judge 2`) rating each Low, Medium or High with rationale and action (`H_verification_and_agents/H3_agents.py`)
- [x] Separate model fallback lists per layer (`config/week2_models.json`, `G_api_and_model_routing/G2_model_router.py`) so failure in one model triggers automatic failover
- [x] Summary: 1 to 2 sentences per clause, adding nothing the quote does not say
- [x] Final verdict categories (Pass, Pass with small risk (discuss), Moderate risk, cannot pass, High risk, reject)
- [x] Missing-clause handling with playbook defaults (General Rule 4)
- [x] Agent design documented: 3-layer architecture, model tiers, plain-Python resumable orchestrator (`L_docs/L2_week2_notes.md`)
- [x] Automatic verification: at least 3 retries with a counter, and escalation to Judge 1 / Judge 2 / human review when retries disagree
- [x] Clause Expected vs Predicted analysis (`J_eval_week2_and_analysis/J1_clause_analysis.py`, `J2_analyze_clauses.py`)
- [x] Optimization (SHA-256 clause cache + selective judge escalation) and benchmark (`I_pipeline_and_optimization/I3_optimizer.py`, `J_eval_week2_and_analysis/J3_eval_week2.py`)
- [x] Run on 4 real + 40 synthetic contracts (`440/440` clauses passing in `--local` mode) and verify `183` pytest tests (`I_pipeline_and_optimization/I6_run_week2.py`)

## Week 3: Safety, evaluation and release (due 20 Dec)

- [ ] Missing-point and unsupported-claim detection, highlighted in the report
- [ ] Prompt-injection test on N2, including contracts stuffed with rule keywords
- [ ] Hidden-text detection
- [ ] Verification checks V1 to V10
- [ ] Full evaluation: confusion matrix, hallucination rate, latency by model
- [ ] Ablation table (with and without the verifier step)
- [ ] LangSmith tracing
- [ ] Streamlit UI with file upload
- [ ] Final report
- [ ] Demo video
- [ ] Final README
