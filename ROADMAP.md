# Roadmap

Contract Review Agent: task list by week. Progress is tracked from the checkboxes in this file.
Week 1 is complete; Weeks 2 and 3 are planned.

## Week 1: Foundation (due 6 Dec)

- [x] Rule book converted to JSON and validated (51 boundary cases + 40 gold ratings)
- [x] 10 questions, one per rule
- [x] Secure multi-format file parser with safety limits
- [x] Prompt-injection detection and quarantine (N2 flagged, the other 3 contracts clean)
- [x] Clause splitter: numbered clauses with page numbers
- [x] Hybrid retrieval (BM25 + vector, RRF) returning one chunk per rule
- [x] Self-check extractor: validate, rerank, retry up to 3 times
- [x] 40 synthetic contracts (20 positive, 20 negative) with the correct chunk marked per rule
- [x] Retrieval evaluation: Recall@k, Precision@k, MRR
- [x] Gold labels and scoring script for the 4 sample contracts
- [x] API manager (key rotation, failover, resumable jobs) and admin dashboard
- [x] Hardened upload filter (5 file families)

## Week 2: Core agents (due 13 Dec)

- [x] Pydantic schemas for clauses and ratings
- [ ] Extraction agent: exact quotes for the 6 clause types (one clause end to end first)
- [ ] Quote verifier: code check that every quote exists in the contract
- [ ] Risk analysis: compare the 10 extracted chunks with the rule book, rate each Low, Medium or High with a reason
- [ ] Summary: 1 to 2 sentences per clause, adding nothing the quote does not say
- [ ] Final verdict categories (pass, pass with small risk, moderate risk, high risk)
- [ ] Missing-clause handling with playbook defaults
- [ ] Agent design: number of agents, framework, model size, offline or online
- [ ] Automatic verification: at least 3 retries with a counter, and escalation when the retries disagree
- [ ] Run on the 40 synthetic contracts and fix errors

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
