# Roadmap

| Week | Due | Work | Status |
|---|---|---|---|
| 1 | Sun 6 Dec | Rule book -> JSON; 10 questions; parse + chunk + hybrid retrieval; self-check retries + rerank; 40 synthetic contracts (20+/20-); Recall/Precision/MRR | **done** |
| 1 (extra) | | API manager: pools, key rotation, failover, health, encrypted keys, resumable jobs, admin dashboard; upload security | **done** |
| 2 | Sun 13 Dec | Risk analysis (LLM pool), 1-2 sentence summaries, verifier agent with >= 3 retries, escalation, verdict categories | next. Add `Stage("risk", ...)` etc. in `src/pipeline.py`, call `manager.call("llm", "chat", ...)` |
| 2-3 | | Injection tests, missing-claim + unsupported-claim detection | |
| 3 | Sun 20 Dec | Full evaluation, Streamlit demo, LangSmith traces, report, video, README | |
